"""HermiT 完整 DL 推理：正常图一致，错误注入不一致。"""
import sys, os, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import owlready2 as ow
java=os.environ.get('JAVA_EXE') or '/opt/homebrew/opt/openjdk/bin/java'
if not Path(java).is_file():java=shutil.which('java')
if not java:raise RuntimeError('请先安装 Java，或设置 JAVA_EXE。')
ow.JAVA_EXE=java
print('HermiT：根据逻辑公理自动归类；未填写字段不等于逻辑矛盾。')
work=ROOT/'.work';work.mkdir(exist_ok=True)
def reason(conflict=False):
    g=graph()
    if conflict:g.parse(ROOT/'ontology/conflict.ttl',format='turtle')
    p=work/('conflict.rdf' if conflict else 'input.rdf');g.serialize(p,format='xml')
    world=ow.World();ont=world.get_ontology(p.as_uri()).load()
    ow.sync_reasoner(world,infer_property_values=True,debug=0)
    return world
world=reason();g=world.as_rdflib_graph()
print('正常图：一致。')
for name in IMPLS:
    obj=world[str(Q[name])]
    types=sorted(c.name for c in obj.INDIRECT_is_a if getattr(c,'iri','').startswith(str(Q)) and c.name in ['PriceImpl','FundamentalImpl','PITImpl','NonPITImpl'])
    print(name+': '+', '.join(types))
    if name.startswith('RSTR'):assert 'PriceImpl' in types
    else:assert 'FundamentalImpl' in types
print('Value composedOf BTOP:',(Q.Value,Q.composedOf,Q.BTOP) in g)
for target in ['MomentumFactor','Momentum']:
    result=(Q.RSTR_JY,Q.contributesTo,Q[target]) in g
    print('RSTR_JY contributesTo '+target+':',result);assert result
assert (Q.BTOP_TEAM_X,RDF.type,Q.PITImpl) not in g and (Q.BTOP_TEAM_X,RDF.type,Q.NonPITImpl) not in g
print('RSTR_LEGACY：无显式复权方式，仍一致；未知值未被补造为一个已命名取值。')
print('BTOP_TEAM_X：PIT 与 NonPIT 均未被推出，不能当作已合规。')
try:
    reason(True)
except ow.OwlReadyInconsistentOntologyError:
    print('注入 conflict.ttl：不一致（函数属性 + 明确不同的两个复权值）。')
else:raise AssertionError('应当检测到不一致')
