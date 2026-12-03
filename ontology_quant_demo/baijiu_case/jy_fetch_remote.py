"""只读 SELECT：白酒案例所需的聚源原始数据，JSON 输出到 stdout，不在远端写任何文件。"""
import sys, json
from datetime import datetime, timezone
sys.path[:0]=['/root/gh_team/apps/api','/opt/jypy-cli/JyPy']
from app.core.config import settings
from app.services.jypy.executor import _make_engine
from sqlalchemy import text
e=_make_engine(settings.JYDB_ENGINE_PRIMARY)
Q={
 # 沪深300 指数本身
 'index': "SELECT InnerCode,SecuCode,SecuAbbr,SecuCategory FROM SecuMain WHERE SecuCode='000300' AND SecuCategory=4",
 # 申万体系中所有曾被归入白酒的记录（含历史版本）
 'industry': "SELECT i.CompanyCode,i.InfoPublDate,i.Standard,i.IfPerformed,i.CancelDate,i.FirstIndustryName,i.SecondIndustryName,i.ThirdIndustryName,i.XGRQ FROM LC_ExgIndustry i WHERE i.ThirdIndustryName LIKE '%白酒%' OR i.SecondIndustryName LIKE '%白酒%'",
 'standards': "SELECT DM,MS FROM CT_SystemConst WHERE LB=1081",
}
out={'source':'聚源 JY','fetched_at':datetime.now(timezone.utc).isoformat()}
with e.connect() as c:
    for k,q in Q.items(): out[k]=[dict(r) for r in c.execute(text(q)).mappings().all()]
    idx=out['index'][0]['InnerCode']
    out['hs300']=[dict(r) for r in c.execute(text("SELECT ic.SecuInnerCode,ic.InDate,ic.OutDate,ic.Flag,s.SecuCode,s.SecuAbbr,s.CompanyCode,s.SecuMarket,s.SecuCategory FROM LC_IndexComponent ic JOIN SecuMain s ON s.InnerCode=ic.SecuInnerCode WHERE ic.IndexInnerCode=:i"),{'i':idx}).mappings().all()]
    comps=sorted({r['CompanyCode'] for r in out['industry']})
    out['secu']=[dict(r) for r in c.execute(text("SELECT InnerCode,CompanyCode,SecuCode,SecuAbbr,ChiName,SecuMarket,SecuCategory,ListedDate,ListedState FROM SecuMain WHERE CompanyCode IN :c AND SecuCategory=1").bindparams(__import__('sqlalchemy').bindparam('c',expanding=True)),{'c':comps}).mappings().all()]
    out['income']=[dict(r) for r in c.execute(text("SELECT CompanyCode,EndDate,InfoPublDate,BulletinType,IfAdjusted,IfMerged,IfComplete,NPParentCompanyOwners,NetProfit,MinorityProfit,UpdateTime FROM LC_IncomeStatementAll WHERE CompanyCode IN :c AND EndDate='2019-12-31'").bindparams(__import__('sqlalchemy').bindparam('c',expanding=True)),{'c':comps}).mappings().all()]
    out['ifadjusted_const']=[dict(r) for r in c.execute(text("SELECT LB,LBMC,DM,MS FROM CT_SystemConst WHERE LBMC LIKE '%调整%' AND LB IN (1474,1078,1150)")).mappings().all()]
print(json.dumps(out,ensure_ascii=False,default=str))
