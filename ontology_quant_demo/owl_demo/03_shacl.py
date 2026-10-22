import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
print('先做 OWL RL 类型推理，再用 SHACL 检查显式数据的完整性。')
ok,report,found=violations()
print('Conforms:',ok)
for node,path,kind in found:print(f'{node} | 缺少 {path} | {kind}')
print('违规数量:',len(found))
assert not ok and {(n,p) for n,p,_ in found}=={('RSTR_LEGACY','adjustment'),('BTOP_TEAM_X','usesPIT')}
report.serialize(ROOT/'.work/shacl-report.ttl',format='turtle')
