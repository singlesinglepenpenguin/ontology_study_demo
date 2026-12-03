"""同一 RSTR 示例的持久化研究流程；无网络、无真实交易或账号服务。"""
import json
from pathlib import Path
from html import escape

from chdb.session import Session
from rdflib import RDF, RDFS, Literal, Namespace, URIRef
from rdflib.namespace import XSD

ROOT = Path(__file__).resolve().parent
Q = Namespace('https://example.org/quant#')
TABLES = ('object', 'link', 'price_version', 'config_version', 'factor_result', 'action_log')


def rows(db, sql):
    return [json.loads(s) for s in str(db.query(sql, 'JSONEachRow')).splitlines() if s]


def insert(db, table, records):
    if records:
        db.query('INSERT INTO factor_study.' + table + ' FORMAT JSONEachRow\n' +
                 '\n'.join(json.dumps(r, ensure_ascii=False) for r in records))


def quote(value):
    return "'" + str(value).replace('\\', '\\\\').replace("'", "\\'") + "'"


def workflow(graph, ratio_start, diff_start, validate_config):
    """重建专用示例表，比较两套实现、历史价格与一次受控配置修订。"""
    db_path = ROOT / '.work/factor-study'
    db_path.mkdir(parents=True, exist_ok=True)
    db = Session(str(db_path))
    try:
        for statement in (ROOT / 'sql_demo/factor_study.sql').read_text().split(';'):
            if statement.strip():
                db.query(statement)
        for name in TABLES:
            db.query('TRUNCATE TABLE factor_study.' + name)
        prices = []
        for uri, version in [(Q.PriceV1, 'V1'), (Q.PriceV2, 'V2')]:
            prices.append(dict(security_id='StockA', version=version,
                               known_at=str(graph.value(uri, Q.knowledgeTime))[:19].replace('T', ' '),
                               last_price=float(graph.value(uri, Q.lastPrice))))
        insert(db, 'price_version', prices)
        configs = []
        for impl in ['RSTR_JY', 'RSTR_TS']:
            configs.append(dict(impl=impl, config_id='C1', vendor=str(graph.value(Q[impl], Q.vendor)).split('#')[-1],
                                adjustment=str(graph.value(Q[impl], Q.adjustment)).split('#')[-1],
                                function_version=str(graph.value(Q[impl], Q.functionVersion)), known_at='2025-06-03 15:00:00'))
        insert(db, 'config_version', configs)

        # 真正遍历 RDF：研究员覆盖哪只股票、维护哪些实现；SQL 使用同一组对象 ID。
        query = '''PREFIX q: <https://example.org/quant#>
SELECT ?researcher ?security ?company ?industry ?index ?impl WHERE {
  ?researcher q:covers ?security ; q:maintains ?impl .
  ?security q:issuedBy ?company ; q:memberOf ?index .
  ?company q:inIndustry ?industry .
  ?impl q:implements q:RSTR .
} ORDER BY ?impl'''
        research = [{k: str(v).split('#')[-1] for k, v in r.asdict().items()} for r in graph.query(query)]
        assert research == [dict(researcher='X研究员', security='StockA', company='ExampleCo',
                                 industry='Manufacturing', index='BroadIndex', impl=n)
                            for n in ['RSTR_JY', 'RSTR_TS']]

        def calculate(impl, cutoff, rid):
            # 两个版本维度分别选择：当时可知的配置 + 当时可知的行情。
            config = rows(db, 'SELECT * FROM factor_study.config_version WHERE impl=' + quote(impl) +
                          ' AND known_at <= toDateTime(' + quote(cutoff) + ",'Asia/Shanghai') ORDER BY known_at DESC, config_id DESC LIMIT 1")[0]
            price = rows(db, "SELECT * FROM factor_study.price_version WHERE security_id='StockA' AND known_at <= toDateTime(" +
                         quote(cutoff) + ",'Asia/Shanghai') ORDER BY known_at DESC, version DESC LIMIT 1")[0]
            start = {'RatioAdj': ratio_start, 'DiffAdj': diff_start}[config['adjustment']]
            record = dict(result_id=rid, run_id='RUN-' + rid, researcher='X研究员', security_id='StockA',
                          impl=impl, config_id=config['config_id'], price_version=price['version'], as_of=cutoff,
                          value=price['last_price'] / start - 1)
            insert(db, 'factor_result', [record])
            observation, run = Q[rid], Q[record['run_id']]
            graph.add((observation, RDF.type, Q.FactorObservation))
            graph.add((observation, Q.forSecurity, Q.StockA))
            graph.add((observation, Q.calculatedBy, Q[impl]))
            graph.add((observation, Q.usedPriceVersion, Q['Price' + price['version']]))
            graph.add((observation, Q.configId, Literal(config['config_id'], datatype=XSD.string)))
            graph.add((observation, Q.value, Literal(str(record['value']), datatype=XSD.decimal)))
            graph.add((observation, Q.generatedBy, run))
            graph.add((run, RDF.type, Q.ResearchRun))
            graph.add((run, Q.requestedBy, Q.X研究员))
            graph.add((run, Q.asOf, Literal(cutoff.replace(' ', 'T') + '+08:00', datatype=XSD.dateTime)))
            return record

        baseline = [calculate(r['impl'], '2025-06-03 17:00:00', 'RES-' + str(i))
                    for i, r in enumerate(research, 1)]
        baseline.append(calculate('RSTR_JY', '2025-06-04 11:00:00', 'RES-3'))

        # 同一结果的下游：生成研究候选与订单草稿，不发送交易指令。
        signal_status = '观察候选' if baseline[0]['value'] > 0.20 else '未入选'
        graph.add((Q.SignalA, RDF.type, Q.Signal))
        graph.add((Q.SignalA, Q.forSecurity, Q.StockA))
        graph.add((Q.SignalA, Q.derivedFrom, Q['RES-1']))
        graph.add((Q.SignalA, Q.proposedFor, Q.PortfolioA))
        graph.add((Q.SignalA, Q.status, Literal(signal_status, datatype=XSD.string)))
        graph.add((Q.SignalA, Q.ruleVersion, Literal('momentum_watch_v1', datatype=XSD.string)))
        if signal_status == '观察候选':
            graph.add((Q.OrderDraft, RDF.type, Q.Order))
            graph.add((Q.OrderDraft, Q.basedOn, Q.SignalA))
            graph.add((Q.OrderDraft, Q.forSecurity, Q.StockA))
            graph.add((Q.OrderDraft, Q.forPortfolio, Q.PortfolioA))
            graph.add((Q.OrderDraft, Q.status, Literal('研究草稿，待人工决策', datatype=XSD.string)))

        def revise(role, adjustment, expected, action_id):
            at = '2025-06-05 10:00:00'
            current = rows(db, "SELECT * FROM factor_study.config_version WHERE impl='RSTR_JY' ORDER BY known_at DESC, config_id DESC LIMIT 1")[0]
            if role != 'researcher':
                status, detail = 'rejected', '当前角色无配置修订权限'
            elif current['config_id'] != expected:
                status, detail = 'rejected', '依据配置已过期，请重新查看当前版本'
            else:
                validate_config(adjustment)  # OWL / SHACL 均检查，再追加配置。
                insert(db, 'config_version', [dict(current, config_id='C2', adjustment=adjustment, known_at=at)])
                graph.remove((Q.RSTR_JY, Q.adjustment, None))
                graph.add((Q.RSTR_JY, Q.adjustment, Q[adjustment]))
                status, detail = 'applied', 'RSTR_JY C1 → C2；RatioAdj → DiffAdj；C1 保留'
            insert(db, 'action_log', [dict(action_id=action_id, actor='X研究员', role=role,
                                          action='ReviseImplementation', status=status, details=detail, at=at)])
            return status

        assert revise('viewer', 'DiffAdj', 'C1', 'ACT-1') == 'rejected'
        assert len(rows(db, "SELECT * FROM factor_study.config_version WHERE impl='RSTR_JY'")) == 1
        assert revise('researcher', 'DiffAdj', 'C1', 'ACT-2') == 'applied'
        after = calculate('RSTR_JY', '2025-06-05 11:00:00', 'RES-4')
        old_again = calculate('RSTR_JY', '2025-06-03 17:00:00', 'RES-5')
        assert old_again['value'] == baseline[0]['value'] and old_again['config_id'] == 'C1'
        assert after['config_id'] == 'C2' and after['price_version'] == 'V2'
        assert abs(after['value'] - baseline[2]['value']) > 0.001
        db.query('OPTIMIZE TABLE factor_study.config_version FINAL')
        assert len(rows(db, "SELECT * FROM factor_study.config_version WHERE impl='RSTR_JY'")) == 2

        objects = []
        for s, _, kind in graph.triples((None, RDF.type, None)):
            if str(s).startswith(str(Q)) and str(kind).startswith(str(Q)):
                objects.append(dict(id=str(s).split('#')[-1], type=str(kind).split('#')[-1], label=str(graph.value(s, RDFS.label) or str(s).split('#')[-1])))
        # 计算实现类型先前通过推理得出；这里保存为对象目录，未改原始事实文件。
        for impl in ['RSTR_JY', 'RSTR_TS']:
            objects.append(dict(id=impl, type='FactorImplementation', label=impl))
        object_ids = {Q[r['id']] for r in objects}
        links = [dict(subject=str(s).split('#')[-1], predicate=str(p).split('#')[-1], object=str(o).split('#')[-1])
                 for s, p, o in graph if s in object_ids and o in object_ids
                 and isinstance(p, URIRef) and str(p).startswith(str(Q))]
        insert(db, 'object', sorted(objects, key=lambda r: (r['type'], r['id'])))
        insert(db, 'link', sorted(links, key=lambda r: (r['subject'], r['predicate'], r['object'])))
        graph.serialize(ROOT / 'outputs/research_current.ttl', format='turtle')
        tables = {name: rows(db, 'SELECT * FROM factor_study.' + name + ' ORDER BY ' +
                  {'object':'type, id', 'link':'subject, predicate, object', 'price_version':'known_at',
                   'config_version':'impl, known_at', 'factor_result':'result_id', 'action_log':'action_id'}[name]) for name in TABLES}
        return dict(research=research, query=query, baseline=baseline, after=after, old_again=old_again,
                    signal=dict(id='SignalA', source='RES-1', threshold=0.20, status=signal_status,
                                portfolio='PortfolioA', order='OrderDraft' if signal_status == '观察候选' else None), tables=tables)
    finally:
        db.close()


def write_report(payload, batch=None):
    """报告逐表读取本次实际数据库快照；不手填业务结果。"""
    def table(records):
        if not records:
            return '<p>无记录</p>'
        keys = list(records[0])
        return '<div class="scroll"><table><thead><tr>' + ''.join('<th>' + escape(k) + '</th>' for k in keys) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + escape(str(r[k])) + '</td>' for k in keys) + '</tr>' for r in records) + '</tbody></table></div>'
    sections = ''.join('<section id="' + name + '"><h2>' + name + ' · ' + str(len(records)) + ' 行</h2>' + table(records) + '</section>' for name, records in payload['tables'].items())
    nav = ' · '.join('<a href="#' + name + '">' + name + '</a>' for name in TABLES)
    def shot(name, title, text, content):
        return '<section class="walkthrough" id="walk-' + name + '"><p class="eyebrow">量化研究 Demo · 实际运行报告</p><h2>' + title + '</h2><p>' + text + '</p>' + content + '</section>'
    configs = payload['tables']['config_version']
    results = payload['tables']['factor_result']
    c1 = [dict(计算实现=r['impl'], 配置版本=r['config_id'], 数据商=r['vendor'],
               复权='等比' if r['adjustment'] == 'RatioAdj' else '等差', 函数版本=r['function_version'])
          for r in configs if r['config_id'] == 'C1']
    scope = table([dict(研究员=r['researcher'], 证券=r['security'], 公司=r['company'], 行业=r['industry'], 指数=r['index'])
                   for r in payload['research'][:1]])
    guided = shot('scope', '01 · 确认研究范围与计算口径',
                  '从同一位研究员及其覆盖的证券出发，找到维护的两套 RSTR 实现。以下是修订前的 C1。',
                  scope + '<h3>同一个 RSTR，两套明确命名的实现</h3>' + table(c1))
    initial = [dict(结果=r['result_id'], 证券=r['security_id'], 实现=r['impl'], 配置=r['config_id'],
                    行情=r['price_version'], 简单动量=f"{r['value']:.6%}")
               for r in results if r['result_id'] in ['RES-1', 'RES-2']]
    guided += shot('compare', '02 · 同一行情，比较两套计算实现',
                   'StockA / 价格 V1 / 函数 simple_momentum_v1 固定。JY 配置使用等比复权，TS 配置使用等差复权。',
                   '<div class="formula">简单动量 = 调整后末价 ÷ 调整后初价 − 1</div>' + table(initial) +
                   '<p class="note">数据商名称是模拟标签；本次比较固定输入与公式，只观察复权配置的差异。</p>')
    signal = payload['signal']
    guided += shot('signal', '03 · 结果连接信号、组合与草稿',
                   '规则 momentum_watch_v1：简单动量大于 20% 时，生成观察候选并保留来源结果。',
                   table([dict(对象='因子结果', 标识=signal['source'], 含义='StockA / RSTR_JY / C1 / V1'),
                          dict(对象='研究信号', 标识=signal['id'], 含义=signal['status'] + '；来源 ' + signal['source']),
                          dict(对象='目标组合', 标识=signal['portfolio'], 含义='持有 StockA；基准 BroadIndex'),
                          dict(对象='订单草稿', 标识=signal['order'] or '无', 含义='研究草稿，待人工决策')]) +
                   '<p class="note">上述关系已写入对象与关系表。观察候选用于研究跟踪，草稿没有发送交易指令。</p>')
    audits = [dict(记录=r['action_id'], 操作人=r['actor'], 角色=r['role'],
                   结果='拒绝' if r['status'] == 'rejected' else '已保存', 说明=r['details'])
              for r in payload['tables']['action_log']]
    config_history = [dict(实现=r['impl'], 配置=r['config_id'],
                           复权='等比' if r['adjustment'] == 'RatioAdj' else '等差', 可知时间=r['known_at'])
                      for r in configs if r['impl'] == 'RSTR_JY']
    guided += shot('revision', '04 · 修订配置，保留版本与操作记录',
                   '同一实现 RSTR_JY 从 C1 等比修订为 C2 等差。函数检查角色、依据版本，并对候选配置执行 OWL / SHACL 校验。',
                   table(audits) + '<h3>配置记录：追加 C2，保留 C1</h3>' + table(config_history) +
                   '<p class="note">此处展示本地函数的角色规则和真实保存记录，不涉及登录或多人审批。</p>')
    replay = [dict(结果=r['result_id'], 研究时点=r['as_of'], 配置=r['config_id'], 行情=r['price_version'],
                   简单动量=f"{r['value']:.6%}", 说明={'RES-1':'原研究结果', 'RES-3':'只更新行情',
                       'RES-4':'按新配置重算', 'RES-5':'修订后复算原时点'}[r['result_id']])
              for r in results if r['result_id'] in ['RES-1', 'RES-3', 'RES-4', 'RES-5']]
    guided += shot('replay', '05 · 新配置重算，旧时点仍可复现',
                   '按研究时点分别选择当时可知的配置与行情。已有 C2 / V2，也不会把它们自动用于更早时点。',
                   table(replay) + '<p class="note">RES-1 与 RES-5 使用同一 C1 / V1，计算结果相同。价格 V2 是本例模拟的数据修订。</p>')
    batch_storage = ''
    if batch is not None:
        from batch_report import guided_report, storage_sections
        guided = guided_report(batch, payload, table, shot)
        batch_storage = storage_sections(batch, table)
    page = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>量化研究 Demo · 实际运行结果</title>
<style>body{font:16px/1.7 system-ui,sans-serif;background:#f4f7fb;color:#192e49;max-width:1260px;margin:32px auto;padding:0 20px}h1{font-size:30px}section{background:white;padding:22px;border:1px solid #d4ddeb;border-radius:12px;margin:22px 0}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:9px 12px;border-bottom:1px solid #dce3ed;white-space:nowrap}th{background:#edf3fb}pre{overflow:auto;background:#eaf0f8;padding:16px}a{color:#225eb8}code{background:#eaf0f8}button{padding:8px 16px}.walkthrough{padding:28px 32px}.walkthrough h2{margin:0 0 12px;font-size:24px}.walkthrough h3{font-size:16px;margin:22px 0 8px}.walkthrough .eyebrow{font-size:12px;letter-spacing:1px;color:#326ab0;margin:0 0 10px}.walkthrough td{white-space:normal}.walkthrough .note{font-size:13px;color:#53647e;margin:18px 0 0}.formula{background:#edf3fb;padding:12px 16px;border-radius:8px;font-weight:600;margin:16px 0}</style>
<h1>本体指导批量研究：实际运行报告</h1><p>同一套 RSTR 配置用于固定模拟股票池的五年月频研究；先查看批量汇总，再追问 StockA 的输入和分红。以下结果来自本轮实际计算与 ClickHouse 查询，证券和行情均为模拟。</p>
<p><b>查看顺序：</b>object / link 看图谱 → price_version / config_version 看两种版本 → factor_result 看计算结果 → action_log 看拒绝与成功修订。</p>
<p>RES-1 / RES-2 比较两种复权；RES-3 使用价格 V2；ACT-1 拒绝 viewer 修改，ACT-2 在程序角色检查及 OWL / SHACL 校验后追加 C2；RES-4 用 C2 重算；RES-5 按过去时点复算，仍返回 C1 / V1。value 是小数收益，乘以 100 即百分比。</p>
<p>本页是运行后导出的报告；重新执行脚本后刷新查看。工具接口已实际执行，未调用 LLM；角色检查是本地函数规则演示，未实现登录认证、多人审批或交易下单。</p>''' + guided + batch_storage + '<nav>' + nav + '</nav><h2>原单窗口示例：图查询与版本操作明细</h2><pre>' + escape(payload['query']) + '</pre>' + table(payload['research']) + sections + '</html>'
    (ROOT / 'outputs/demo-report.html').write_text(page)


def inspect(sql=None):
    db = Session(str(ROOT / '.work/factor-study'))
    try:
        query = sql or 'SELECT * FROM factor_study.factor_result ORDER BY result_id'
        # 此命令只提供查询。完整示例写入由 workflow 完成。
        if not query.lstrip().upper().startswith('SELECT ') or ';' in query:
            raise ValueError('请传入单条 SELECT 查询')
        print(str(db.query(query, 'PrettyCompact')))
    finally:
        db.close()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='查询量化示例的持久化 ClickHouse 本地库')
    parser.add_argument('--sql', help='单条 SELECT；默认查看所有计算结果')
    inspect(parser.parse_args().sql)
