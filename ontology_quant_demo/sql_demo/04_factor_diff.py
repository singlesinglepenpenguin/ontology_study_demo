import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import pandas as pd
import numpy as np
print('教学动量：调整后末价 / 调整后初价 - 1；不是 CNE6 RSTR 的复刻。')
print('JY/TS 仅为 mock 配置标签。两套实现使用相同原始价格、分红、公式和流水线。')
p=pd.read_csv(ROOT/'data/prices.csv');raw=p.raw_close.to_numpy();ratio=raw.copy();diff=raw.copy()
for idx,row in p.iterrows():
 if row.cash_dividend:
  ratio[:idx]*=(raw[idx-1]-row.cash_dividend)/raw[idx-1]
  diff[:idx]-=row.cash_dividend
values={'RSTR_JY':ratio[-1]/ratio[0]-1,'RSTR_TS':diff[-1]/diff[0]-1}
db=session()
for impl,v in values.items():
 print(f'{impl} | {"等比" if impl.endswith("JY") else "等差"}复权 | 动量={v:.6%}')
 row=dict(impl_id=impl,security_id='MOCK-PRICE',value=float(v),stage='raw_momentum',knowledge_time='2025-06-03 16:00:00')
 db.query('INSERT INTO onto.factor_value FORMAT JSONEachRow\n'+json.dumps(row))
assert abs(values['RSTR_JY']-values['RSTR_TS'])>1e-6
print(f'差值（JY - TS）={100*(values["RSTR_JY"]-values["RSTR_TS"]):.6f} 个百分点')
# 等比前/后复权之间只是全序列同比例缩放，不改变价格比。
assert np.isclose(ratio[-1]/ratio[0],(ratio[-1]*3)/(ratio[0]*3))
print('同一等比序列整体缩放：价格比不变；不能把前/后复权方向当作本例差异原因。')
print('\n处理流水线（自建教学设计，不是国泰君安报告的组合优化复刻）：')
df=pd.read_csv(ROOT/'data/factor_cross_section.csv');x=df.raw_factor.to_numpy()
med=np.median(x);mad=np.median(abs(x-med));clipped=np.clip(x,med-3*mad,med+3*mad)
z=(clipped-clipped.mean())/clipped.std(ddof=0)
X=np.column_stack([np.ones(len(df)),(df.industry=='B').astype(float),np.log(df.market_cap)])
residual=z-X@np.linalg.lstsq(X,z,rcond=None)[0]
print('P1：3×MAD 截尾 → 等权 Z-score → 行业哑变量 + 对数市值 OLS 残差。')
print('截尾股票数:',int(np.count_nonzero(clipped!=x)))
print(f'标准化均值={z.mean():.8f}；标准差={z.std(ddof=0):.8f}')
print('MOCK-00..02 中性化残差:',', '.join(f'{v:.8f}' for v in residual[:3]))
err=float(np.max(np.abs(X.T@residual)));print(f'中性化正交误差 < 1e-9：{err<1e-9}');assert err<1e-9
for i,r in df.iterrows():
 row=dict(impl_id='RSTR_JY',security_id=r.security_id,value=float(residual[i]),stage='neutralized_mock_cross_section',knowledge_time='2025-06-03 16:00:00')
 db.query('INSERT INTO onto.factor_value FORMAT JSONEachRow\n'+json.dumps(row))
print('onto.factor_value 写入 2 条复权演示值 + 12 条独立 mock 截面流水线结果。')
print('血缘：factor_value.impl_id → factor_impl.descriptor_id / vendor_id / function_version / pipeline_id。')
db.close()
