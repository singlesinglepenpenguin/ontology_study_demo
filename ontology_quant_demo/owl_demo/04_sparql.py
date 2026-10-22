import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
print('SPARQL：查询推理后的因子元数据和人工标注的 mock 文档；没有调用大模型。')
g=inferred(True);_,report,issues=violations();g+=report
prefix='PREFIX q: <https://example.org/quant#> PREFIX sh: <http://www.w3.org/ns/shacl#> '
def show(title,query):
    print('\n'+title)
    result=list(g.query(prefix+query))
    for row in result:print(' | '.join(short(x) for x in row))
    return result
r=show('不可直接回测（明确非 PIT，或 SHACL 未通过）：','''SELECT DISTINCT ?impl WHERE {
 { ?impl a q:NonPITImpl } UNION { ?r a sh:ValidationResult; sh:focusNode ?impl }
} ORDER BY ?impl''')
assert {short(x[0]) for x in r}=={'BTOP_TS_LATEST','BTOP_TEAM_X','RSTR_LEGACY'}
show('RSTR_JY / RSTR_TS 配置差异：','''SELECT ?property ?jy ?ts WHERE {
 VALUES ?property { q:vendor q:adjustment q:functionVersion q:pipeline }
 q:RSTR_JY ?property ?jy . q:RSTR_TS ?property ?ts . FILTER(?jy != ?ts)
} ORDER BY ?property''')
show('风格大类的数据血缘：','''SELECT ?style ?impl WHERE { ?style a q:StyleCategory . ?impl q:contributesTo ?style } ORDER BY ?style ?impl''')
show('同一描述子的实现数量：','''SELECT ?descriptor (COUNT(?impl) AS ?count) WHERE { ?impl q:implements ?descriptor } GROUP BY ?descriptor ORDER BY ?descriptor''')
r=show('10 份文档按已确认的同一事件归并（保留文档来源）：','''SELECT ?event (COUNT(DISTINCT ?doc) AS ?documents) WHERE {
 ?doc q:asserts ?claim . ?claim q:about ?event
} GROUP BY ?event ORDER BY ?event''')
assert sum(int(x[1]) for x in r)==10
show('每个事件对应的券商来源：','''SELECT DISTINCT ?event ?broker WHERE {
 ?doc q:asserts/q:about ?event; q:broker ?broker
} ORDER BY ?event ?broker''')
r=show('同公司、指标、期间、单位（均为亿元）的不一致数值：','''SELECT DISTINCT ?company ?metric ?period ?v1 ?v2 WHERE {
 ?c1 q:company ?company; q:metric ?metric; q:period ?period; q:value ?v1 .
 ?c2 q:company ?company; q:metric ?metric; q:period ?period; q:value ?v2 . FILTER(?v1 < ?v2)
} ORDER BY ?company ?metric ?v1 ?v2''')
assert len(r)==1
show('按我方首次可知时间确定首发（本样本不代表预测能力）：','''SELECT ?event ?broker ?time WHERE {
 ?doc q:asserts/q:about ?event; q:broker ?broker; q:knowledgeTime ?time .
 FILTER NOT EXISTS { ?other q:asserts/q:about ?event; q:knowledgeTime ?earlier . FILTER(?earlier < ?time) }
} ORDER BY ?event ?broker''')
r=show('lead_ratio = 首次覆盖事件数 / 该券商覆盖事件数（并列首发均计入）：','''SELECT ?broker ?covered (COUNT(DISTINCT ?firstEvent) AS ?first) ((COUNT(DISTINCT ?firstEvent)*1.0/?covered) AS ?lead_ratio) WHERE {
 { SELECT ?broker (COUNT(DISTINCT ?event) AS ?covered) WHERE {
   ?doc q:broker ?broker; q:asserts/q:about ?event .
 } GROUP BY ?broker }
 OPTIONAL { ?firstDoc q:broker ?broker; q:asserts/q:about ?firstEvent; q:knowledgeTime ?time .
   FILTER NOT EXISTS { ?other q:asserts/q:about ?firstEvent; q:knowledgeTime ?earlier . FILTER(?earlier < ?time) }
 }
} GROUP BY ?broker ?covered ORDER BY ?broker''')
assert len(r)==3 and all(int(row[1])==3 and int(row[2])==1 for row in r)
