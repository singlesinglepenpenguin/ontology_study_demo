import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
print('chDB：负面客户事件沿 supplies_to 反向传到供应商，事件和关系都按时点过滤。')
db=session();asof='2025-06-03 09:30:00'
sql=f"""
WITH toDateTime('{asof}','Asia/Shanghai') AS asof,
visible_events AS (
 SELECT * FROM onto.event WHERE knowledge_time <= asof
 ORDER BY knowledge_time DESC LIMIT 1 BY event_type,event_id
)
SELECT l.src_id AS supplier,e.event_id,round(e.sign*e.magnitude*l.weight,6) AS shock
FROM visible_events e JOIN onto.link l
 ON l.dst_id=JSONExtractString(e.payload,'subject_id') AND l.link_type='supplies_to'
WHERE e.sign < 0 AND e.announce_time BETWEEN asof-INTERVAL 20 DAY AND asof
 AND l.disclosed_at<=asof AND toDate(asof) BETWEEN l.valid_from AND l.valid_to
ORDER BY supplier,event_id
"""
r=rows(db,sql)
for x in r:print(f"{x['supplier']} | {x['event_id']} | shock={x['shock']:.6f}")
assert r==[{'supplier':'CO-B','event_id':'E-CUSTOMER','shock':-0.06}]
print('排除：CO-C 的关系尚未披露；CO-D 的关系已失效；E-FUTURE 尚未知。')
print('E-CUSTOMER 的后续修订幅度 0.4 未泄漏；时点内版本幅度为 0.2。')
db.close()
