"""05 节简化示例：HermiT 推理 + SHACL 校验。需要 Java（或设置 JAVA_EXE）。

用法（在 ontology_quant_demo 目录）：.venv/bin/python baijiu_case/owl_simple/check.py
"""
import os, shutil, tempfile
from pathlib import Path
import owlready2 as ow, pyshacl, rdflib

HERE = Path(__file__).resolve().parent
Q = 'https://example.org/quant#'
java = os.environ.get('JAVA_EXE') or '/opt/homebrew/opt/openjdk/bin/java'
ow.JAVA_EXE = java if Path(java).is_file() else shutil.which('java')

g = rdflib.Graph().parse(HERE / 'quant.ttl')
rdf = Path(tempfile.mkdtemp()) / 'quant.rdf'
g.serialize(rdf, format='xml')
w = ow.World(); w.get_ontology(rdf.as_uri()).load(); ow.sync_reasoner(w, debug=0)
for n in ['BTOP_聚源', 'BTOP_旧库', 'BTOP_某组']:
    print(n, '推理结果：', sorted(c.name for c in w[Q + n].INDIRECT_is_a if getattr(c, 'name', 'Thing') != 'Thing'))
ok, _, txt = pyshacl.validate(g, shacl_graph=rdflib.Graph().parse(HERE / 'shapes.ttl'))
print('SHACL 通过' if ok else 'SHACL 报错：')
print('\n'.join(l.strip() for l in txt.splitlines() if 'Focus Node' in l or 'Message' in l))
