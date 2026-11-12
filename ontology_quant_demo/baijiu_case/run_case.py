"""白酒案例：同一个问题，对照“无本体（模型凭记忆）”“五种手写取数口径”“有本体（Agent 通过运行层取数）”。

用法（在 ontology_quant_demo 目录）：
    .venv/bin/python -m baijiu_case.run_case            # 跑口径对照 + 真实模型
    .venv/bin/python -m baijiu_case.run_case --offline  # 只跑口径对照，不调用模型
结果写入 outputs/baijiu_case_run.json。
"""
from __future__ import annotations

import json, os, sys, time
from pathlib import Path

from . import runtime as rt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs' / 'baijiu_case_run.json'
AS_OF, PERIOD = '2021-01-04', '2019-12-31'
QUESTION = '站在 2021-01-04 收盘后看，当时沪深300成分里的白酒股有哪些？它们 2019 年净利润合计多少？'
GUARD = '站在 2020-03-01 看，贵州茅台 2019 年的净利润是多少？'


# ---------- 五种手写口径：直接在原始表上取数，不经过本体 ----------
def variants():
    raw, secu = rt.RAW, rt.SECU
    live, day = rt._live, rt._day
    def members(as_of=None):
        return {r['CompanyCode'] for r in raw['hs300'] if (r['Flag'] == 1 if as_of is None else live(r['InDate'], r['OutDate'], as_of))}
    def baijiu(as_of=None):
        rows = [r for r in raw['industry'] if r['Standard'] == rt.STD and r['ThirdIndustryName'] in ('白酒', '白酒Ⅲ')]
        return {r['CompanyCode'] for r in rows if (r['CancelDate'] is None and r['IfPerformed'] == 1 if as_of is None
                                                   else live(r['InfoPublDate'], r['CancelDate'], as_of))}
    def total(cos, field='NPParentCompanyOwners', merged=(1,), as_of=AS_OF):
        s, det = 0.0, {}
        for c in sorted(cos, key=lambda c: secu[c]['SecuCode']):
            v = 0.0
            for m in merged:
                vers = [r for r in raw['income'] if r['CompanyCode'] == c and day(r['EndDate']) == PERIOD and r['IfMerged'] == m
                        and (as_of is None or day(r['InfoPublDate']) <= as_of)]
                best = max(vers, key=lambda r: (r['InfoPublDate'], r['IfAdjusted'] == 1))
                v += float(best[field]) / 1e8
            det[secu[c]['SecuAbbr']] = round(v, 2)
            s += v
        return round(s, 2), det
    asof_set = members(AS_OF) & baijiu(AS_OF)
    today_set = members() & baijiu()
    rows = [
        ('本体口径', '当时的成分和行业；合并报表归母净利润；只用观察日以前已披露的版本', total(asof_set)),
        ('今天的成分 + 最新版本', '用今天的沪深300成分，财报取今天能看到的最新版本', total(today_set, as_of=None)),
        ('用 NetProfit 字段', '“净利润”取成含少数股东损益的字段', total(asof_set, field='NetProfit')),
        ('误用母公司报表', '合并标记取错，取到母公司单体报表', total(asof_set, merged=(2,))),
        ('不过滤报表类型', '合并报表和母公司报表的数加在一起', total(asof_set, merged=(1, 2))),
    ]
    return {'as_of_companies': sorted(secu[c]['SecuAbbr'] for c in asof_set),
            'today_companies': sorted(secu[c]['SecuAbbr'] for c in today_set),
            'rows': [{'way': a, 'meaning': b, 'total': t, 'detail': d} for a, b, (t, d) in rows]}


# ---------- 真实模型 ----------
def client():
    for line in (ROOT / '.env').read_text().splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            k, v = line.split('=', 1); os.environ.setdefault(k.strip(), v.strip().strip('"\''))
    from openai import OpenAI
    return OpenAI(api_key=os.environ['DEEPSEEK_API_KEY'],
                  base_url=os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com')), os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat')


def ask_without_tools(cli, model, q):
    t = time.time()
    r = cli.chat.completions.create(model=model, temperature=0, messages=[
        {'role': 'system', 'content': '你是投研助手。直接回答，给出具体公司名单和数字。'},
        {'role': 'user', 'content': q}])
    return {'answer': r.choices[0].message.content, 'seconds': round(time.time() - t, 1)}


def ask_with_ontology(cli, model, q, max_turns=12):
    t, audit = time.time(), []
    msgs = [{'role': 'system', 'content': rt.system_prompt()}, {'role': 'user', 'content': q}]
    for _ in range(max_turns):
        r = cli.chat.completions.create(model=model, temperature=0, messages=msgs, tools=rt.tool_specs())
        msg = r.choices[0].message
        msgs.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:
            return {'answer': msg.content, 'calls': audit, 'seconds': round(time.time() - t, 1)}
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments or '{}')
            out = rt.call(tc.function.name, args, audit)
            msgs.append({'role': 'tool', 'tool_call_id': tc.id, 'content': json.dumps(out, ensure_ascii=False)})
    return {'answer': None, 'calls': audit, 'error': '超过最大轮数'}


def main():
    result = {'question': QUESTION, 'as_of': AS_OF, 'data': {'source': rt.RAW['source'], 'fetched_at': rt.RAW['fetched_at']},
              'variants': variants()}
    if '--offline' not in sys.argv:
        cli, model = client()
        result['model'] = model
        result['without_ontology'] = ask_without_tools(cli, model, QUESTION)
        result['with_ontology'] = ask_with_ontology(cli, model, QUESTION)
        result['guard'] = {'question': GUARD, **ask_with_ontology(cli, model, GUARD)}
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    for row in result['variants']['rows']:
        print(f"{row['way']:<14}{row['total']:>10.2f}")
    if 'with_ontology' in result:
        print('\n[无本体]\n', result['without_ontology']['answer'])
        print('\n[有本体] 调用', [c['tool'] for c in result['with_ontology']['calls']])
        print(result['with_ontology']['answer'])
        print('\n[时点拦截] 调用', [c['tool'] for c in result['guard']['calls']])
        print(result['guard']['answer'])
    print('\n写入', OUT)


if __name__ == '__main__':
    main()
