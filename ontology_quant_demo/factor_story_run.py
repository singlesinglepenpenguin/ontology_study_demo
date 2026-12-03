"""路演单一示例：同一动量指标的配置、推理、校验、数值与可知版本。"""
import csv
import json
import os
import tempfile
from pathlib import Path

import owlready2 as ow
from rdflib import Graph, RDF, Namespace, Literal
from pyshacl import validate
from research_workflow import workflow, write_report
from batch_research import run_batch

ROOT = Path(__file__).resolve().parent
Q = Namespace('https://example.org/quant#')
SH = Namespace('http://www.w3.org/ns/shacl#')
ow.JAVA_EXE = os.environ.get('JAVA_EXE', '/opt/homebrew/opt/openjdk/bin/java')


def load():
    g = Graph()
    for filename in ['fibo/fibo_subset.ttl', 'ontology/quant_ext.ttl',
                     'ontology/research_ext.ttl', 'data/research_context.ttl']:
        g.parse(ROOT / filename, format='turtle')
    facts = Graph().parse(ROOT / 'data/factor_impls.ttl', format='turtle')
    names = ['Momentum', 'MomentumFactor', 'RSTR', 'RSTR_JY', 'RSTR_TS',
             'JY', 'TS', 'RatioAdj', 'DiffAdj', 'FactorValues']
    allowed = {Q[n] for n in names}
    for s, p, o in facts:
        if s in allowed and (p == RDF.type or not str(o).startswith(str(Q)) or o in allowed):
            g.add((s, p, o))
    g.set((Q.FactorValues, Q.tableName, Literal('factor_study.factor_result')))
    # 只取本次解释所需的两个复权值；保持原模型中“二者不同”的事实。
    g.parse(data='@prefix q: <https://example.org/quant#> . '
                 '@prefix owl: <http://www.w3.org/2002/07/owl#> . '
                 'q:RatioAdj owl:differentFrom q:DiffAdj .', format='turtle')
    return g


def reason(g):
    with tempfile.TemporaryDirectory(prefix='factor-story-') as tmp:
        path = Path(tmp) / 'input.rdf'
        g.serialize(path, format='xml')
        world = ow.World()
        world.get_ontology(path.as_uri()).load()
        ow.sync_reasoner(world, infer_property_values=True, debug=0)
        return world


def check(g):
    ok, report, _ = validate(g, shacl_graph=str(ROOT / 'ontology/shapes.ttl'), inference='owlrl')
    violations = sorted([
        str(report.value(r, SH.focusNode)).removeprefix(str(Q)) + ' / ' +
        str(report.value(r, SH.resultPath)).removeprefix(str(Q))
        for r in report.subjects(RDF.type, SH.ValidationResult)
    ])
    return bool(ok), violations


def main():
    base = load()
    world = reason(base)
    classification = []
    for name in ['RSTR_JY', 'RSTR_TS']:
        types = {c.name for c in world[str(Q[name])].INDIRECT_is_a if hasattr(c, 'name')}
        assert 'PriceImpl' in types and 'FactorImplementation' in types
        classification.append(f'{name}: FactorImplementation, PriceImpl')
    lineage = (Q.RSTR_JY, Q.contributesTo, Q.Momentum) in world.as_rdflib_graph()
    assert lineage
    normal_ok, normal_errors = check(load())
    assert normal_ok and not normal_errors

    missing = load()
    missing.remove((Q.RSTR_JY, Q.adjustment, None))
    reason(missing)  # 仍一致；未命名值不能等同于显式填好字段。
    missing_ok, missing_errors = check(missing)
    assert not missing_ok and missing_errors == ['RSTR_JY / adjustment']
    conflict = load()
    conflict.add((Q.RSTR_TS, Q.adjustment, Q.RatioAdj))
    try:
        reason(conflict)
    except ow.OwlReadyInconsistentOntologyError:
        conflict_detected = True
    else:
        raise AssertionError('必须识别互相矛盾的复权值')

    rows = list(csv.DictReader((ROOT / 'data/prices.csv').open()))
    raw = [float(r['raw_close']) for r in rows]
    ratio, diff = raw.copy(), raw.copy()
    for i, row in enumerate(rows):
        dividend = float(row['cash_dividend'])
        if dividend:
            for j in range(i):
                ratio[j] *= (raw[i - 1] - dividend) / raw[i - 1]
                diff[j] -= dividend
    jy, ts = ratio[-1] / ratio[0] - 1, diff[-1] / diff[0] - 1
    assert round(jy * 100, 6) == 23.646896
    assert round(ts * 100, 6) == 24.133531

    (ROOT / 'outputs').mkdir(exist_ok=True)
    base.serialize(ROOT / 'outputs/research_baseline.ttl', format='turtle')

    def validate_config(adjustment):
        if adjustment not in ['RatioAdj', 'DiffAdj']:
            raise ValueError('未支持的复权方式')
        candidate = load()
        candidate.set((Q.RSTR_JY, Q.adjustment, Q[adjustment]))
        reason(candidate)
        assert check(candidate)[0], '候选配置必须通过 SHACL'

    # 图查询、按时点选数、保存结果、拒绝越权、追加配置、重新计算和历史复现。
    study = workflow(load(), ratio[0], diff[0], validate_config)
    selected = [dict(asof=r['as_of'], version=r['price_version'], value=r['value'])
                for r in [study['baseline'][0], study['baseline'][2]]]
    assert [r['version'] for r in selected] == ['V1', 'V2']
    assert study['baseline'][0]['value'] == jy and study['baseline'][1]['value'] == ts

    batch = run_batch(load())
    result = dict(
        reasoning='正常数据：OWL 一致。\n' + '\n'.join(classification) +
                  '\nRSTR_JY contributesTo Momentum: True',
        validation='正常数据：SHACL 通过。\n' +
                   '在副本中删除 RSTR_JY.adjustment：OWL 仍一致；SHACL 不通过。\n' +
                   '缺项：RSTR_JY / adjustment。\n' +
                   '在另一个副本中给 RSTR_TS 同时写入 DiffAdj 与 RatioAdj：OWL 不一致。',
        calculation=f'RSTR_JY | 等比复权 | 动量={jy:.6%}\n' +
                    f'RSTR_TS | 等差复权 | 动量={ts:.6%}\n' +
                    f'差值（JY − TS）={100 * (jy - ts):.6f} 个百分点',
        versions='\n'.join(f"截至 {r['asof']}：{r['version']}；RSTR_JY={r['value']:.6%}" for r in selected),
        research='StockA → issuedBy ExampleCo → inIndustry Manufacturing；StockA → memberOf BroadIndex\n' +
                 '\n'.join(f"{r['researcher']} → covers {r['security']}；maintains {r['impl']} → implements RSTR" for r in study['research']),
        actions='\n'.join(f"{r['action_id']} | {r['role']} | {r['status']} | {r['details']}" for r in study['tables']['action_log']) +
                f"\nRES-3：修订前 C1 / V2 = {study['baseline'][2]['value']:.6%}" +
                f"\nRES-4：修订后 C2 / V2 = {study['after']['value']:.6%}" +
                f"\nRES-5：回到过去 C1 / V1 = {study['old_again']['value']:.6%}（与 RES-1 相同）",
        values=dict(jy=jy, ts=ts, ratio_start=ratio[0], diff_start=diff[0],
                    last=raw[-1], revised_last=119, revisions=selected),
        study=study, batch=batch,
    )
    target = ROOT / 'outputs/factor_story.json'
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    write_report(study, batch)
    print('批量研究：240 只股票 × 60 个月 × 2 套共用配置；17,280 条价格，28,800 条因子值。')
    print('工具响应仅包含汇总、5 条差异样本；StockA 的 13 点输入与分红按需查询。')
    print('单一量化研究示例完成：图谱查询、推理、校验、复权比较、价格修订、受控配置修改和历史复现。')
    for key in ['research', 'calculation', 'versions', 'actions']:
        print('\n' + result[key])
    print('\n数据库：' + str(ROOT / '.work/factor-study'))
    print('查看效果：' + str(ROOT / 'outputs/demo-report.html'))


if __name__ == '__main__':
    main()
