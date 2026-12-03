"""运行层：读取 ontology.json，在本地聚源快照上执行查询。普通程序，不调用任何模型。

工具清单由本体定义生成（指标枚举来自 metrics）。每次调用写入审计记录：参数、按定义编译出的查询说明、结果。
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ONTO = json.loads((HERE / 'ontology.json').read_text(encoding='utf-8'))
RAW = json.loads((HERE / 'data' / 'jy_raw.json').read_text(encoding='utf-8'))

SECU = {r['CompanyCode']: r for r in RAW['secu'] if r['SecuMarket'] in (83, 90)}
BY_CODE = {r['SecuCode']: r['CompanyCode'] for r in SECU.values()}
STD = ONTO['objects']['Industry']['standard']['code']


class ToolError(Exception):
    pass


def _day(v):
    return None if v in (None, 'None') else str(v)[:10]


def _live(start, end, as_of):
    return _day(start) <= as_of and (_day(end) is None or _day(end) > as_of)


def _check_date(as_of):
    if not as_of or len(as_of) != 10 or as_of[4] != '-' or as_of[7] != '-':
        raise ToolError('必须给出观察日 as_of，格式 YYYY-MM-DD')
    return as_of


def _name(cc):
    return SECU[cc]['SecuAbbr']


# ---------- 工具 ----------

def resolve_entity(name: str, kind: str):
    """把自然语言名称换成本体里的唯一对象。"""
    key = name.replace(' ', '')
    if kind == 'index':
        hits = [(k, v) for k, v in ONTO['objects']['Index']['instances'].items()
                if key in [a.replace(' ', '') for a in v['aliases']]]
        if len(hits) != 1:
            raise ToolError(f'指数“{name}”未登记或有歧义')
        k, v = hits[0]
        return {'kind': 'index', 'name': k, 'code': v['code']}
    if kind == 'industry':
        hits = [k for k, v in ONTO['objects']['Industry']['instances'].items() if key in v['aliases']]
        if len(hits) != 1:
            raise ToolError(f'行业“{name}”未登记或有歧义')
        return {'kind': 'industry', 'name': hits[0], 'standard': ONTO['objects']['Industry']['standard']['name']}
    if kind == 'company':
        hits = [r for r in SECU.values() if key in (r['SecuAbbr'], r['SecuCode'], r['ChiName'])
                or key in r['SecuAbbr']]
        if not hits:
            raise ToolError(f'公司“{name}”未找到')
        if len(hits) > 1:
            return {'kind': 'company', 'ambiguous': True,
                    'candidates': [{'code': r['SecuCode'], 'name': r['SecuAbbr']} for r in hits]}
        r = hits[0]
        return {'kind': 'company', 'code': r['SecuCode'], 'name': r['SecuAbbr']}
    raise ToolError('kind 只能是 index、industry、company')


def describe_metric(term: str):
    """查指标口径：返回本体里写明的定义。"""
    for mid, m in ONTO['metrics'].items():
        if term == mid or term in m['synonyms'] or term == m['label']:
            return {'metric': mid, **{k: m[k] for k in ('label', 'statement', 'period', 'version', 'unit')},
                    'note': m.get('note', '')}
    raise ToolError(f'“{term}”没有登记的口径定义')


def screen_companies(index_code: str, industry: str, as_of: str):
    """按观察日取指数成分和行业归属，由程序取交集。"""
    as_of = _check_date(as_of)
    idx = {v['code']: v for v in ONTO['objects']['Index']['instances'].values()}.get(index_code)
    if idx is None:
        raise ToolError(f'指数代码 {index_code} 未登记')
    names = ONTO['objects']['Industry']['instances'].get(industry, {}).get('names')
    if not names:
        raise ToolError(f'行业 {industry} 未登记')
    members = {r['CompanyCode'] for r in RAW['hs300'] if _live(r['InDate'], r['OutDate'], as_of)}
    inds = {r['CompanyCode'] for r in RAW['industry']
            if r['Standard'] == STD and r['ThirdIndustryName'] in names
            and _live(r['InfoPublDate'], r['CancelDate'], as_of)}
    both = sorted(members & inds, key=lambda c: SECU[c]['SecuCode'])
    return {
        'as_of': as_of,
        'index_members': len(members),
        'industry_members': len(inds),
        'companies': [{'code': SECU[c]['SecuCode'], 'name': _name(c)} for c in both],
        'compiled': (f'成分：LC_IndexComponent 中 InDate <= {as_of} 且 (OutDate 为空或 > {as_of})；'
                     f'行业：LC_ExgIndustry 中 Standard = {STD}、三级行业 ∈ {names}、'
                     f'InfoPublDate <= {as_of} 且 (CancelDate 为空或 > {as_of})；交集由程序计算'),
    }


def get_metric(metric: str, stock_codes: list[str], period_end: str, as_of: str):
    """按本体口径取数，并由程序加总。"""
    as_of = _check_date(as_of)
    m = ONTO['metrics'].get(metric)
    if m is None:
        raise ToolError(f'指标 {metric} 未在本体中定义')
    st = m['statement']
    rows, missing, total = [], [], 0.0
    for code in stock_codes:
        cc = BY_CODE.get(code)
        if cc is None:
            raise ToolError(f'证券代码 {code} 未找到，请先 resolve_entity')
        vers = [r for r in RAW['income'] if r['CompanyCode'] == cc and _day(r['EndDate']) == period_end
                and r[st['field']] == st['value']]
        seen = [r for r in vers if _day(r['InfoPublDate']) <= as_of]
        if not seen:
            first = min((_day(r['InfoPublDate']) for r in vers), default=None)
            missing.append({'code': code, 'name': _name(cc),
                            'reason': f'{as_of} 时该报告期尚未披露' + (f'，首次披露于 {first}' if first else '')})
            continue
        best = max(seen, key=lambda r: (r['InfoPublDate'], r['IfAdjusted'] == 1))
        v = float(best[m['field']]) / 1e8
        total += v
        rows.append({'code': code, 'name': _name(cc), 'value': round(v, 2), 'published': _day(best['InfoPublDate']),
                     'version': '调整版' if best['IfAdjusted'] == 1 else '首次披露版'})
    return {
        'metric': m['label'], 'unit': m['unit'], 'period_end': period_end, 'as_of': as_of,
        'rows': rows, 'not_visible': missing,
        'total': round(total, 2) if rows else None, 'total_complete': not missing,
        'compiled': (f'LC_IncomeStatementAll：字段 {m["field"]}；{st["field"]} = {st["value"]}（{st["label"]}）；'
                     f'EndDate = {period_end}；InfoPublDate <= {as_of}；每家取最新一版；加总由程序计算'),
    }


TOOLS = {f.__name__: f for f in (resolve_entity, describe_metric, screen_companies, get_metric)}


def tool_specs():
    """由本体生成给模型看的工具清单（OpenAI function 格式）。模型看不到表名和字段名。"""
    metric_ids = list(ONTO['metrics'])
    metric_desc = '；'.join(f'{k} = {v["label"]}' for k, v in ONTO['metrics'].items())
    s = lambda name, desc, props, req: {'type': 'function', 'function': {
        'name': name, 'description': desc,
        'parameters': {'type': 'object', 'properties': props, 'required': req, 'additionalProperties': False}}}
    date = {'type': 'string', 'description': '观察日 YYYY-MM-DD：只能使用这一天及以前已公开的信息'}
    return [
        s('resolve_entity', '把名称换成本体里的唯一对象（指数、行业或公司）。任何取数前先调用。',
          {'name': {'type': 'string'}, 'kind': {'type': 'string', 'enum': ['index', 'industry', 'company']}},
          ['name', 'kind']),
        s('describe_metric', '查一个指标在本体里的口径定义。', {'term': {'type': 'string'}}, ['term']),
        s('screen_companies', '按观察日取指数成分与行业归属的交集，由程序计算。',
          {'index_code': {'type': 'string'}, 'industry': {'type': 'string'}, 'as_of': date},
          ['index_code', 'industry', 'as_of']),
        s('get_metric', f'按本体口径取财务指标并由程序加总。可选指标：{metric_desc}。',
          {'metric': {'type': 'string', 'enum': metric_ids},
           'stock_codes': {'type': 'array', 'items': {'type': 'string'}},
           'period_end': {'type': 'string', 'description': '报告期末，如 2019-12-31'},
           'as_of': date},
          ['metric', 'stock_codes', 'period_end', 'as_of']),
    ]


def system_prompt():
    rules = '\n'.join(f'- {r}' for r in ONTO['rules'])
    return ('你是投研取数助手，只能通过工具取数，不能凭记忆给出任何数字。\n'
            f'本体规则：\n{rules}\n'
            '步骤：先 resolve_entity 确认对象，再 describe_metric 确认口径，再 screen_companies 和 get_metric。'
            '回答时列出公司、数值、合计，并说明口径和观察日；工具返回看不到或不适用时如实说明。')


def call(name, args, audit):
    try:
        out = TOOLS[name](**args)
        ok = True
    except (ToolError, TypeError) as e:
        out, ok = {'error': str(e)}, False
    audit.append({'tool': name, 'args': args, 'ok': ok, 'result': out})
    return out
