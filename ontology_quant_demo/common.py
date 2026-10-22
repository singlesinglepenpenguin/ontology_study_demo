"""共用加载器；不连接网络，不触碰其他项目的数据。"""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef
from owlrl import DeductiveClosure, OWLRL_Semantics
ROOT = Path(__file__).resolve().parent
Q = Namespace('https://example.org/quant#')
SH = Namespace('http://www.w3.org/ns/shacl#')
IMPLS = ['RSTR_JY','RSTR_TS','RSTR_LEGACY','BTOP_JY_PIT','BTOP_TS_LATEST','BTOP_TEAM_X']
def graph(sellside=False):
    g=Graph()
    for p in ['fibo/fibo_subset.ttl','ontology/quant_ext.ttl','data/factor_impls.ttl']:
        g.parse(ROOT/p,format='turtle')
    if sellside:g.parse(ROOT/'data/sellside_docs.ttl',format='turtle')
    return g

def inferred(sellside=False):
    g=graph(sellside); DeductiveClosure(OWLRL_Semantics).expand(g);return g

def short(x):
    s=str(x)
    return s.removeprefix(str(Q)) if s.startswith(str(Q)) else s

def violations(g=None):
    from pyshacl import validate
    g=graph() if g is None else g
    ok,report,_=validate(g,shacl_graph=str(ROOT/'ontology/shapes.ttl'),inference='owlrl')
    rows=sorted((short(report.value(r,SH.focusNode)),short(report.value(r,SH.resultPath)),short(report.value(r,SH.sourceConstraintComponent)).split('#')[-1]) for r in report.subjects(RDF.type,SH.ValidationResult))
    return ok,report,rows

def session():
    from chdb.session import Session
    p=ROOT/'.work/chdb';p.mkdir(parents=True,exist_ok=True)
    return Session(str(p))

def rows(db,sql):
    import json
    return [json.loads(x) for x in str(db.query(sql,'JSONEachRow')).splitlines() if x]

def init_sql(db):
    import csv, json
    for sql in (ROOT/'sql_demo/01_schema.sql').read_text().split(';'):
        if sql.strip():db.query(sql)
    tables={'event':'events.csv','link':'links.csv','statement_version':'statement_versions.csv','factor_impl':'factor_impls.csv'}
    for table,file in tables.items():
        records=list(csv.DictReader((ROOT/'data'/file).open()))
        for row in records:
            for key in ['confidence','magnitude','weight']:
                if key in row:row[key]=float(row[key])
            if 'sign' in row:row['sign']=int(row['sign'])
        if records:db.query('INSERT INTO onto.'+table+' FORMAT JSONEachRow\n'+'\n'.join(json.dumps(r) for r in records))
