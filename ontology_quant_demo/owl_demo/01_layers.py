"""同样的声明事实，在三种语义下产生什么不同结果。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from owlrl import RDFS_Semantics
print('同一份数据：RDF 记录事实，RDFS 推类型，OWL RL 再推分类和血缘。')
print('这里只打印预先选定的业务三元组，省略标准词汇的闭包。')
checks=[(Q.RSTR_JY,RDF.type,Q.FactorImplementation),(Q.Value,Q.composedOf,Q.BTOP),(Q.RSTR_JY,RDF.type,Q.PriceImpl),(Q.RSTR_JY,Q.contributesTo,Q.Momentum),(Q.BTOP_JY_PIT,RDF.type,Q.PITImpl)]
previous=set()
for name,semantics in [('RDF',None),('RDFS',RDFS_Semantics),('OWL RL',OWLRL_Semantics)]:
    g=graph()
    if semantics:DeductiveClosure(semantics).expand(g)
    found={t for t in checks if t in g}
    print(f'\n{name}：')
    if not found-previous:print('  以上目标三元组均未新增。')
    for s,p,o in sorted(found-previous,key=str):print(f'  + {short(s)} {"a" if p==RDF.type else short(p)} {short(o)}')
    previous=found
assert all(t in g for t in checks)
