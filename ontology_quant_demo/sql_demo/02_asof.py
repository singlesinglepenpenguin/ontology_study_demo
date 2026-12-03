import sys,csv,json
from decimal import Decimal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
print('chDB：同一份 2024A 财报按决策时点选版本；利润来自公告，市值为 mock。')
print('披露日期已核实；日内入库时间统一假设为披露日 23:59:59（上海），不是实测时间。')
db=session();init_sql(db)
cap=next(csv.DictReader((ROOT/'data/market_caps.csv').open()));asof=cap['decision_time'];mcap=Decimal(cap['market_cap'])
base="SELECT version_id,toString(profit) AS profit,toString(knowledge_time) AS known FROM onto.statement_version WHERE company_id='603690' AND report_period='2024A' "
old=rows(db,base+f"AND knowledge_time <= toDateTime('{asof}','Asia/Shanghai') ORDER BY knowledge_time DESC,version_id DESC LIMIT 1")[0]
latest=rows(db,base+'ORDER BY knowledge_time DESC,version_id DESC LIMIT 1')[0]
print(f'决策时点：{asof}；模拟总市值：{mcap:,.0f} 元。')
for label,r in [('正确 as-of',old),('错误使用事后最新版本',latest)]:
 ep=Decimal(r['profit'])/mcap;print(f"{label} | {r['version_id']} | 归母净利润 {Decimal(r['profit']):,.2f} 元 | EP(LYR)={ep:.8%}")
assert old['version_id']=='V1' and latest['version_id']=='V2'
assert Decimal(old['profit'])>0>Decimal(latest['profit'])
print('更正后查询：2026-05-06 能看到 V2。2025-06-03 的 LYR 是 2024A；这里只比较该报告期版本。')
late=rows(db,base+"AND knowledge_time <= toDateTime('2026-05-06 09:30:00','Asia/Shanghai') ORDER BY knowledge_time DESC LIMIT 1")[0];assert late['version_id']=='V2'
# 追加版表在实际合并后仍保有两个版本。
db.query('OPTIMIZE TABLE onto.statement_version FINAL')
assert rows(db,'SELECT count() AS n FROM onto.statement_version')[0]['n']==2
print('执行物理合并后：V1、V2 两行均保留。')
print('生命周期（教学执行）：抽取公告数值 → 确认来源/口径 → 发出股票池复核标记 → 留痕；不生成真实订单。')
for i,action in enumerate(['ExtractRestatement','ConfirmEvent','FlagUniverseReview','ReviewEvent'],1):
 params=json.dumps({'event_id':'RESTATEMENT-603690','statement_id':'FS-603690-2024A','new_version':'V2','old_version':'V1','mock_workflow':True})
 entry=dict(action_id=f'00000000-0000-0000-0000-{i:012d}',action_type=action,params=params,actor='demo-researcher',model_ver='manual-v1',ts=f'2026-05-06 09:3{i}:00.000')
 db.query('INSERT INTO onto.action_log FORMAT JSONEachRow\n'+json.dumps(entry))
print('action_log：'+', '.join(x['action_type'] for x in rows(db,'SELECT action_type FROM onto.action_log ORDER BY ts')))
db.close()
