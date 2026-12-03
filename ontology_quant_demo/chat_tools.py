"""量化对话的六个业务工具；本体目录、时点事件查询和真实重算。"""
import calendar
import json
import math
from datetime import date

from chdb.session import Session
from rdflib import Graph, RDF, RDFS

from batch_research import (ROOT, DB_PATH, AS_OF, SNAPSHOT, Q, query, quote,
                            resolve_catalog, compute_values, compare_implementations, inspect_stock_window)


def schema(name, description, properties=None, required=None):
    return dict(type='function', function=dict(name=name, description=description,
                parameters=dict(type='object', properties=properties or {}, required=required or [], additionalProperties=False)))


STRING = {'type': 'string'}
TOOLS = [
    schema('get_unlock_case_contract', '读取第6站真实解禁案例的范围、观察日期、对象关系和计算规则。仅两份核对过的历史公告，解禁不等于减持。'),
    schema('query_unlock_calendar', '按观察日期筛选本例未来30自然日的已披露解禁公告，实际核对聚源与公告并计算股东合计和总股本占比。as_of必填；metric只支持unlock_ratio、unlock_shares；stock_code可选。返回公式、股东和公告链接。',
           {'as_of': STRING, 'metric': STRING, 'stock_code': STRING}, ['as_of']),
    schema('get_factor_lab_contract', '查询真实聚源日行情因子研究的本体约束、默认配方与真实快照；新建动量/反转及回测首先调用本工具。'),
    schema('validate_factor_spec', '构建并校验因子配方。spec_json 为配方 JSON 字符串，支持窗口、跳过期、方向、分组、成本与日期；执行 SHACL，失败不得回测。',
           {'spec_json': STRING}, ['spec_json']),
    schema('run_factor_backtest', '使用真实 JY 本地 Parquet 实际计算因子、分组组合与基准、逐笔扣费、持仓漂移及 IC；本轮必须先校验相同 spec_json。只写本地结果，源库无写入。',
           {'spec_json': STRING}, ['spec_json']),
    schema('inspect_factor_run', '查询已完成的真实因子研究；可按证券和信号日期追查输入端点、重算值和下一交易日成交记录。',
           {'report_ref': STRING, 'security_id': STRING, 'signal_date': STRING}, ['report_ref']),
    schema('list_factors', '查询本体目录中真实登记且可计算的因子；区分指标与计算实现，不虚构目录之外的因子。'),
    schema('get_factor_definition', '从本体主动查询 RSTR 的含义、公式、窗口、两套 C1 复权配置、数据引用、函数入口。计算前必须查询。',
           {'factor_id': STRING}, ['factor_id']),
    schema('get_research_scope', '查询指定股票池、可用数据的日期与知悉时点；把最近五年明确为示例最新完整的 60 个月，不猜今天有数据。',
           {'pool_id': STRING}, ['pool_id']),
    schema('query_events', '按生效日期、系统可知时点、证券筛选事件，返回数量、样本及对口径的处理规则。全池计算前，查询覆盖输入窗口的全池事件。',
           {'start_date': STRING, 'end_date': STRING, 'security_id': STRING, 'as_of': STRING}, ['start_date', 'end_date']),
    schema('calculate_momentum', '实际重新计算五年月度动量并比较两套复权配置；先在本轮查定义、股票池和全输入区间事件。只返回汇总和差异样本，不返回全量数据。',
           {'factor_id': STRING, 'pool_id': STRING, 'start_date': STRING, 'end_date': STRING},
           ['factor_id', 'pool_id', 'start_date', 'end_date']),
    schema('inspect_stock_window', '追查指定股票某月的结果、13 点输入、分红及配置；只获取这个窗口的证据。',
           {'security_id': STRING, 'observation_date': STRING}, ['security_id', 'observation_date']),
]
LABELS = dict(list_factors='查询因子目录', get_factor_definition='读取 RSTR 计算口径',
              get_research_scope='确认股票池与研究时间', query_events='按时间查询事件并检查复权处理',
              calculate_momentum='重算五年月度动量并比较配置', inspect_stock_window='追查单只股票的输入与事件')
LABELS.update(get_factor_lab_contract='查询真实因子研究规范与快照', validate_factor_spec='执行本体配方校验',
              run_factor_backtest='运行真实行情因子与组合回测', inspect_factor_run='核对真实因子运行证据')
LABELS.update(get_unlock_case_contract='读取解禁案例规则', query_unlock_calendar='核对公告并计算解禁规模')


class QuantTools:
    def __init__(self):
        from factor_lab.tools import FactorLabTools
        from factor_lab.ontology import CONTRACT
        self.factor_lab = FactorLabTools()
        self.graph = Graph().parse(ROOT / 'outputs/batch_catalog.ttl', format='turtle')
        self.graph.parse(CONTRACT, format='turtle')
        self.configs, self.tables = resolve_catalog(self.graph)
        self.definition_read = False
        self.scope_read = False
        self.events_checked = False

    def list_factors(self):
        factors = sorted(set(self.graph.objects(None, Q.implements)))
        return dict(factors=[dict(id=str(f).split('#')[-1], name=str(self.graph.value(f, RDFS.label) or f),
                                 implementations=sorted(str(i).split('#')[-1] for i in self.graph.subjects(Q.implements, f))) for f in factors],
                    real_data_factor=dict(id='LocalMomentum', source='JY', tool='get_factor_lab_contract',
                                          meaning='可配置日频动量/反转，真实数据及分组回测'),
                    note='RSTR_JY / RSTR_TS 为旧模拟演示；LocalMomentum 为真实 JY 日行情研究，分别使用各自数据与工具。')

    def get_factor_definition(self, factor_id):
        if factor_id != 'RSTR':
            raise ValueError('旧示例口径只支持 RSTR；真实数据因子使用 get_factor_lab_contract')
        self.definition_read = True
        return dict(factor_id='RSTR', meaning='以历史收益信息描述动量；本例使用简单价格比，不复刻 CNE6 RSTR。',
                    formula='调整后末价 / 调整后初价 - 1', configurations=self.configs,
                    point_count=13, frequency='模拟日历月末', window_intervals=12, input_snapshot_id=SNAPSHOT,
                    datasets=self.tables, function='simple_momentum_v1',
                    event_rule='现金分红按各自等比/等差配置调整历史价格；不因此更改窗口或擅自切换配置。',
                    scope_rule='两套配置供整个研究池共用，StockA 只是传入的一个证券。',
                    config_id_scope='C1 在各个实现内部编号，不是一个全局共用配置对象。')

    def get_research_scope(self, db, pool_id):
        if pool_id != 'ResearchPool':
            raise ValueError('当前目录只登记 ResearchPool 固定模拟股票池')
        count = query(db, 'SELECT count() AS n FROM batch_study.universe_member WHERE pool_id=' + quote(pool_id))[0]['n']
        self.scope_read = True
        return dict(pool_id=pool_id, securities=count, result_start='2020-06-30', result_end='2025-05-31', months=60,
                    input_start='2019-06-30', input_end='2025-05-31', input_months=72,
                    input_snapshot_id=SNAPSHOT, as_of=AS_OF, timezone='Asia/Shanghai',
                    note='最近五年以示例数据最新完整月份为锚，不是现实今天前五年；固定池，未做逐月信息集回测。')

    def query_events(self, db, start_date, end_date, security_id='', as_of=AS_OF):
        start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
        if not date(2019, 6, 30) <= start <= end <= date(2025, 5, 31):
            raise ValueError('事件区间必须在快照覆盖的 2019-06-30—2025-05-31 内')
        if as_of > AS_OF or len(as_of) != 19:
            raise ValueError('系统可知时点不能晚于快照固定研究时点 ' + AS_OF)
        from datetime import datetime
        datetime.strptime(as_of, '%Y-%m-%d %H:%M:%S')
        where = 'input_snapshot_id=' + quote(SNAPSHOT) + ' AND effective_date > ' + quote(start_date) + \
                ' AND effective_date <= ' + quote(end_date) + ' AND known_at <= ' + quote(as_of)
        if security_id:
            if not query(db, 'SELECT security_id FROM batch_study.universe_member WHERE security_id=' + quote(security_id)):
                raise ValueError('股票不在本例研究池中')
            where += ' AND security_id=' + quote(security_id)
        count = query(db, 'SELECT count() AS events, uniqExact(security_id) AS securities FROM batch_study.corporate_event WHERE ' + where)[0]
        samples = query(db, 'SELECT * FROM batch_study.corporate_event WHERE ' + where +
                        ' ORDER BY security_id, effective_date LIMIT 5')
        if not security_id and start_date == '2019-06-30' and end_date == '2025-05-31' and as_of == AS_OF:
            self.events_checked = True
        return dict(filters=dict(start_exclusive=start_date, end_inclusive=end_date, security_id=security_id or '全研究池', as_of=as_of),
                    input_snapshot_id=SNAPSHOT, **count, samples=samples,
                    coverage='本输入只登记现金分红；不能据此声称不存在停牌或其他未登记事件。',
                    impact=dict(requires_adjustment=bool(count['events']), changes_window=False, changes_configuration=False,
                                treatment='按已登记的等比/等差复权处理窗口内分红，保持 12 个月窗口；不能把未复权价格跳变直接当作动量变化。',
                                causal_claim='事件关联和口径差异不证明它造成了市场涨跌。'))

    def calculate_momentum(self, db, factor_id, pool_id, start_date, end_date):
        if (factor_id, pool_id, start_date, end_date) != ('RSTR', 'ResearchPool', '2020-06-30', '2025-05-31'):
            raise ValueError('此最小 Demo 仅支持本例最新五年的固定范围，请使用 get_research_scope 返回的日期')
        if not (self.definition_read and self.scope_read and self.events_checked):
            raise ValueError('请先在本轮调用 get_factor_definition、get_research_scope，并对 2019-06-30—2025-05-31 全池调用 query_events')
        market = query(db, 'SELECT p.* FROM ' + self.tables['MonthlyPrices'] + ' p INNER JOIN ' + self.tables['ResearchPool'] +
                       " u ON p.security_id=u.security_id WHERE u.pool_id='ResearchPool' AND p.input_snapshot_id='M1' AND p.known_at <= " +
                       quote(AS_OF) + ' ORDER BY p.security_id,p.observation_date')
        events = query(db, "SELECT * FROM batch_study.corporate_event WHERE input_snapshot_id='M1' AND known_at <= " + quote(AS_OF))
        computed = compute_values(market, events, self.configs)
        stored = query(db, "SELECT * FROM batch_study.factor_value WHERE run_id='BATCH-001'")
        index = {(r['security_id'], r['observation_date'], r['impl'], r['config_id'], r['input_snapshot_id']): r['value'] for r in stored}
        if len(computed) != len(index):
            raise ValueError('输入或配置与已登记结果不一致，请重新生成教学数据')
        for result in computed:
            key = tuple(result[k] for k in ['security_id', 'observation_date', 'impl', 'config_id', 'input_snapshot_id'])
            if key not in index or not math.isclose(result['value'], index[key], abs_tol=1e-12):
                raise ValueError('本次重算与已登记结果不一致，不能复用旧汇总')
        result = compare_implementations(db)
        result.update(execution='本轮实际重算，并逐值核对；结果一致，复用原数值表，不重复写入 28,800 条结果。',
                      computed_values=len(computed), read_prices=len(market), event_check='已按时间查询全输入区间事件',
                      function_version='simple_momentum_v1', caveat='动量均值不是组合收益；模拟数据不构成策略验证。')
        result['statistic_scope'] = '均值覆盖全池所有证券和全部结果月份，不是某一个月份的横截面均值。'
        result['display_summary'] = [dict(实现=r['impl'], 动量均值=f"{r['mean_value']:.6%}",
                                        最小值=f"{r['min_value']:.6%}", 最大值=f"{r['max_value']:.6%}") for r in result['summary']]
        return result

    def call(self, name, arguments):
        if name not in LABELS or not isinstance(arguments, dict):
            raise ValueError('未知业务工具')
        if name in {'get_unlock_case_contract', 'query_unlock_calendar'}:
            from unlock_case.runtime import call
            return call(name, arguments)
        from factor_lab.tools import NAMES
        if name in NAMES:
            return self.factor_lab.call(name, arguments)
        if name in ['list_factors', 'get_factor_definition']:
            return getattr(self, name)(**arguments)
        db = Session(str(DB_PATH))
        try:
            if name == 'inspect_stock_window':
                return inspect_stock_window(db, arguments['security_id'], arguments['observation_date'])
            return getattr(self, name)(db, **arguments)
        finally:
            db.close()
