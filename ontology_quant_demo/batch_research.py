"""本体目录 → 批量数据与函数 → 小型工具响应 → 单股票证据查询。全为模拟数据。"""
import calendar
import csv
import json
import math
from datetime import date, timedelta
from pathlib import Path

from chdb.session import Session
from rdflib import Graph, Literal, Namespace, RDF

ROOT = Path(__file__).resolve().parent
Q = Namespace('https://example.org/quant#')
DB_PATH = ROOT / '.work/batch-study'
SNAPSHOT = 'M1'
RUN = 'BATCH-001'
AS_OF = '2025-06-03 17:00:00'


def query(db, sql):
    return [json.loads(line) for line in str(db.query(sql, 'JSONEachRow')).splitlines() if line]


def quote(value):
    return "'" + str(value).replace('\\', '\\\\').replace("'", "\\'") + "'"


def insert(db, name, records):
    for start in range(0, len(records), 4000):
        db.query('INSERT INTO batch_study.' + name + ' FORMAT JSONEachRow\n' +
                 '\n'.join(json.dumps(r, ensure_ascii=False) for r in records[start:start + 4000]))


def month_end(index):
    number = 2019 * 12 + 5 + index
    year, month0 = divmod(number, 12)
    return date(year, month0 + 1, calendar.monthrange(year, month0 + 1)[1])


def generate_inputs():
    """72 个月输入，前 12 个月预热，产生 60 个月研究结果。StockA 末 13 点沿用原例。"""
    with (ROOT / 'data/prices.csv').open(newline='') as stream:
        original = list(csv.DictReader(stream))
    securities = ['StockA'] + [f'SIM-{i:03}' for i in range(2, 241)]
    prices, events = [], []
    for stock_index, security in enumerate(securities):
        accumulated = 0
        for i in range(72):
            dividend = 0
            if stock_index == 0:
                raw = 65 + 0.58 * i + 0.7 * math.sin(i / 4)
                if i >= 59:
                    raw = float(original[i - 59]['raw_close'])
                    dividend = float(original[i - 59]['cash_dividend'])
            else:
                dividend = round(0.4 + (stock_index % 9) * 0.15, 6) if i % 12 == 5 else 0
                accumulated += dividend
                raw = (35 + stock_index * 0.45) * math.exp((0.003 + (stock_index % 13) * 0.0004) * i)
                raw += 1.2 * math.sin(i / 3 + stock_index) - accumulated
            day = month_end(i)
            prices.append(dict(security_id=security, observation_date=day.isoformat(),
                               input_snapshot_id=SNAPSHOT, raw_close=round(raw, 6),
                               known_at=str(day + timedelta(days=1)) + ' 09:00:00'))
            if dividend:
                events.append(dict(event_id='DIV-' + security + '-' + day.isoformat(), security_id=security,
                                   event_type='cash_dividend', effective_date=day.isoformat(),
                                   amount_per_share=dividend, input_snapshot_id=SNAPSHOT,
                                   known_at=str(day - timedelta(days=2)) + ' 12:00:00'))
    return securities, prices, events


def simple_momentum_v1(window, events, adjustment):
    if adjustment not in ('RatioAdj', 'DiffAdj'):
        raise ValueError('未登记的复权方式')
    if len(window) != 13 or any(r['raw_close'] <= 0 for r in window):
        raise ValueError('需要 13 个正值月度价格点')
    for left, right in zip(window, window[1:]):
        previous = date.fromisoformat(left['observation_date'])
        current = date.fromisoformat(right['observation_date'])
        if current.year * 12 + current.month != previous.year * 12 + previous.month + 1:
            raise ValueError('窗口月份不连续')
    adjusted = [r['raw_close'] for r in window]
    by_date = {e['effective_date']: e['amount_per_share'] for e in events}
    for index in range(1, len(window)):
        dividend = by_date.get(window[index]['observation_date'], 0)
        if dividend:
            previous = window[index - 1]['raw_close']
            if dividend >= previous:
                raise ValueError('分红金额需要核对')
            for earlier in range(index):
                if adjustment == 'RatioAdj':
                    adjusted[earlier] *= (previous - dividend) / previous
                elif adjustment == 'DiffAdj':
                    adjusted[earlier] -= dividend
                else:
                    raise ValueError('未登记的复权方式')
    if min(adjusted) <= 0:
        raise ValueError('调整后价格需要核对')
    return adjusted[-1] / adjusted[0] - 1


FUNCTIONS = {'simple_momentum_v1': simple_momentum_v1}


def resolve_catalog(graph):
    """读图取得实现、显式配置和工具；只允许登记的函数，不执行图中的任意代码。"""
    configs = []
    for configuration in graph.subjects(RDF.type, Q.ImplementationConfiguration):
        impl = graph.value(configuration, Q.configurationOf)
        if (impl, Q.implements, Q.RSTR) not in graph:
            continue
        tool = graph.value(impl, Q.calculationTool)
        function = str(graph.value(tool, Q.entrypoint))
        if function not in FUNCTIONS or str(graph.value(configuration, Q.functionVersion)) != function:
            raise ValueError('工具与函数版本不匹配')
        if int(graph.value(tool, Q.lookbackIntervals)) != 12:
            raise ValueError('此函数只支持 12 个月间隔')
        configs.append(dict(impl=str(impl).split('#')[-1], config_id=str(graph.value(configuration, Q.configId)),
                            adjustment=str(graph.value(configuration, Q.configuredAdjustment)).split('#')[-1],
                            function_version=function, window_intervals=12))
    configs.sort(key=lambda r: r['impl'])
    if len(configs) != 2:
        raise ValueError('本次比较需明确指定两套配置')
    tables = {name: str(graph.value(Q[name], Q.storageTable))
              for name in ['ResearchPool', 'MonthlyPrices', 'CorporateEvents', 'BatchFactorValues']}
    expected = {'ResearchPool': 'batch_study.universe_member', 'MonthlyPrices': 'batch_study.market_price',
                'CorporateEvents': 'batch_study.corporate_event', 'BatchFactorValues': 'batch_study.factor_value'}
    if tables != expected:
        raise ValueError('数据引用不在本地允许列表')
    return configs, tables


def compute_values(market, actions, configs, run_id=RUN):
    """共用计算入口：只消费数据层输入，返回批量数值，调用方决定怎样保存或汇总。"""
    by_stock, by_event = {}, {}
    for row in market:
        by_stock.setdefault(row['security_id'], []).append(row)
    for row in actions:
        by_event.setdefault(row['security_id'], []).append(row)
    values = []
    for security, history in by_stock.items():
        for end in range(12, len(history)):
            window = history[end - 12:end + 1]
            for config in configs:
                value = FUNCTIONS[config['function_version']](window, by_event.get(security, []), config['adjustment'])
                values.append(dict(security_id=security, observation_date=history[end]['observation_date'], impl=config['impl'],
                                   config_id=config['config_id'], input_snapshot_id=SNAPSHOT, value=value, run_id=run_id))
    return values


def compare_implementations(db):
    """从已物化的数值表返回小型响应；不向调用方传回全量数值。"""
    run = query(db, 'SELECT * FROM batch_study.research_run WHERE run_id=' + quote(RUN))[0]
    summary = query(db, 'SELECT impl, count() AS observations, uniqExact(security_id) AS securities, '
                    'uniqExact(observation_date) AS months, avg(value) AS mean_value, min(value) AS min_value, max(value) AS max_value '
                    'FROM batch_study.factor_value WHERE run_id=' + quote(RUN) + ' GROUP BY impl ORDER BY impl')
    differences = """SELECT a.security_id, a.observation_date, a.value AS ratio_value, b.value AS diff_value,
        (a.value-b.value)*100 AS difference_pp FROM batch_study.factor_value a
        INNER JOIN batch_study.factor_value b ON a.security_id=b.security_id AND a.observation_date=b.observation_date
        AND a.input_snapshot_id=b.input_snapshot_id
        WHERE a.impl='RSTR_JY' AND b.impl='RSTR_TS' AND a.run_id='BATCH-001' AND b.run_id='BATCH-001'"""
    top = query(db, differences + ' ORDER BY abs(difference_pp) DESC, a.security_id, a.observation_date LIMIT 5')
    comparison = query(db, 'SELECT count() AS compared_pairs, avg(abs(difference_pp)) AS mean_absolute_difference_pp, '
                       'max(abs(difference_pp)) AS max_absolute_difference_pp FROM (' + differences + ')')[0]
    return dict(tool='compare_implementations', run_id=RUN, request=json.loads(run['parameters']),
                summary=summary, comparison=comparison, top_differences=top)


def inspect_stock_window(db, security='StockA', month='2025-05-31'):
    end = date.fromisoformat(month)
    start = date(end.year - 1, end.month, calendar.monthrange(end.year - 1, end.month)[1])
    predicate = 'security_id=' + quote(security) + ' AND input_snapshot_id=' + quote(SNAPSHOT)
    prices = query(db, 'SELECT * FROM batch_study.market_price WHERE ' + predicate +
                   ' AND observation_date BETWEEN ' + quote(start) + ' AND ' + quote(end) + ' ORDER BY observation_date')
    if len(prices) != 13:
        raise ValueError('找不到完整的 13 点窗口')
    events = query(db, 'SELECT * FROM batch_study.corporate_event WHERE ' + predicate +
                   ' AND effective_date > ' + quote(start) + ' AND effective_date <= ' + quote(end) + ' ORDER BY effective_date')
    values = query(db, 'SELECT * FROM batch_study.factor_value WHERE ' + predicate +
                   ' AND observation_date=' + quote(end) + ' ORDER BY impl')
    configs = query(db, 'SELECT * FROM batch_study.implementation_config ORDER BY impl')
    for result in values:
        config = next(c for c in configs if c['impl'] == result['impl'] and c['config_id'] == result['config_id'])
        assert math.isclose(result['value'], FUNCTIONS[config['function_version']](prices, events, config['adjustment']), abs_tol=1e-12)
    return dict(tool='inspect_stock_window', security_id=security, observation_date=month,
                snapshot_id=SNAPSHOT, prices=prices, events=events, values=values, configs=configs,
                explanation='分红记录说明需要复权；复权配置解释两套数值的差异，不构成事件对市场价格的因果判断。')


def run_batch(graph):
    graph.parse(ROOT / 'data/batch_catalog.ttl', format='turtle')
    from pyshacl import validate
    conforms, _, report = validate(graph, shacl_graph=str(ROOT / 'ontology/shapes.ttl'), inference='owlrl')
    if not conforms:
        raise ValueError('批量目录配置未通过 SHACL：' + report)
    configs, tables = resolve_catalog(graph)
    securities, prices, events = generate_inputs()
    data_dir = ROOT / 'data/batch'
    data_dir.mkdir(exist_ok=True)
    for name, records in [('market_price', prices), ('corporate_event', events)]:
        with (data_dir / (name + '.csv')).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
    DB_PATH.mkdir(parents=True, exist_ok=True)
    db = Session(str(DB_PATH))
    try:
        db.query('CREATE DATABASE IF NOT EXISTS batch_study')
        schemas = {
            'universe_member': 'pool_id String, security_id String',
            'market_price': 'security_id String, observation_date Date, input_snapshot_id String, raw_close Float64, known_at DateTime',
            'corporate_event': 'event_id String, security_id String, event_type String, effective_date Date, amount_per_share Float64, input_snapshot_id String, known_at DateTime',
            'implementation_config': 'impl String, config_id String, adjustment String, function_version String, window_intervals UInt16',
            'factor_value': 'security_id String, observation_date Date, impl String, config_id String, input_snapshot_id String, value Float64, run_id String',
            'research_run': 'run_id String, pool_id String, start_date Date, end_date Date, input_snapshot_id String, as_of DateTime, parameters String',
        }
        for name, columns in schemas.items():
            db.query('CREATE TABLE IF NOT EXISTS batch_study.' + name + ' (' + columns + ') ENGINE=MergeTree ORDER BY tuple()')
            db.query('TRUNCATE TABLE batch_study.' + name)
        insert(db, 'universe_member', [dict(pool_id='ResearchPool', security_id=s) for s in securities])
        insert(db, 'market_price', prices)
        insert(db, 'corporate_event', events)
        insert(db, 'implementation_config', configs)
        # 从目录指定的数据库表读取批量输入，而非让语言模型逐行处理。
        market = query(db, 'SELECT p.* FROM ' + tables['MonthlyPrices'] + ' p INNER JOIN ' + tables['ResearchPool'] +
                       " u ON p.security_id=u.security_id WHERE u.pool_id='ResearchPool' AND p.input_snapshot_id='M1' AND p.known_at <= " +
                       quote(AS_OF) + ' ORDER BY p.security_id, p.observation_date')
        actions = query(db, 'SELECT * FROM ' + tables['CorporateEvents'] + " WHERE input_snapshot_id='M1' AND known_at <= " + quote(AS_OF))
        values = compute_values(market, actions, configs)
        insert(db, 'factor_value', values)
        request = dict(factor='RSTR', pool='ResearchPool', start='2020-06-30', end='2025-05-31',
                       implementations=[c['impl'] for c in configs], configurations=configs,
                       input_snapshot_id=SNAPSHOT, as_of=AS_OF, timezone='Asia/Shanghai')
        insert(db, 'research_run', [dict(run_id=RUN, pool_id='ResearchPool', start_date=request['start'], end_date=request['end'],
                                       input_snapshot_id=SNAPSHOT, as_of=AS_OF, parameters=json.dumps(request))])
        compact = compare_implementations(db)
        summary, top, comparison = compact['summary'], compact['top_differences'], compact['comparison']
        counts = {name: int(query(db, 'SELECT count() AS n FROM batch_study.' + name)[0]['n']) for name in schemas}
        assert counts['market_price'] == 240 * 72 and counts['factor_value'] == 240 * 60 * 2
        assert counts['implementation_config'] == 2 and comparison['compared_pairs'] == 14400
        evidence = inspect_stock_window(db)
        assert round(evidence['values'][0]['value'] * 100, 6) == 23.646896
        assert round(evidence['values'][1]['value'] * 100, 6) == 24.133531
        # 图谱保存目录与研究运行引用；不为 28,800 个因子值生成节点或复制价格序列。
        graph.add((Q.BatchResearch, RDF.type, Q.ResearchRun))
        graph.add((Q.BatchResearch, Q.usesUniverse, Q.ResearchPool))
        graph.add((Q.BatchResearch, Q.inputSnapshotId, Literal(SNAPSHOT)))
        graph.add((Q.BatchResearch, Q.resultDataset, Q.BatchFactorValues))
        graph.add((Q.BatchResearch, Q.requestedBy, Q.X研究员))
        graph.add((Q.BatchResearch, Q.usedConfiguration, Q.BatchC1JY))
        graph.add((Q.BatchResearch, Q.usedConfiguration, Q.BatchC1TS))
        assert not list(graph.subjects(RDF.type, Q.FactorObservation)), '批量因子值不写入图谱'
        graph.serialize(ROOT / 'outputs/batch_catalog.ttl', format='turtle')
        manifest = dict(snapshot_id=SNAPSHOT, available_at=AS_OF, timezone='Asia/Shanghai',
                        frequency='模拟日历月末', first_observation='2019-06-30', last_observation='2025-05-31',
                        price_records=counts['market_price'], event_records=counts['corporate_event'],
                        input_files=['data/batch/market_price.csv', 'data/batch/corporate_event.csv'],
                        description='本地教学运行重建的完整价格与事件快照，不是生产环境不可变存储服务。')
        (data_dir / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
        (ROOT / 'outputs/agent_payload.json').write_text(json.dumps(compact, ensure_ascii=False, indent=2) + '\n')
        payload = dict(request=request, counts=counts, configs=configs, tables=tables, summary=summary,
                       comparison=comparison, top_differences=top, evidence=evidence,
                       response_bytes=len(json.dumps(compact, ensure_ascii=False).encode()),
                       semantics='按运行时可知的 M1 快照重算历史月份，不宣称逐月重放当时信息集的历史回测。')
        (ROOT / 'outputs/batch_study.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
        return payload
    finally:
        db.close()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='按股票与月末日期查询已计算的结果及输入证据')
    parser.add_argument('--stock', default='StockA')
    parser.add_argument('--month', default='2025-05-31')
    parser.add_argument('--summary', action='store_true', help='只返回批量比较的汇总与五条差异样本')
    args = parser.parse_args()
    db = Session(str(DB_PATH))
    try:
        response = compare_implementations(db) if args.summary else inspect_stock_window(db, args.stock, args.month)
        print(json.dumps(response, ensure_ascii=False, indent=2))
    finally:
        db.close()
