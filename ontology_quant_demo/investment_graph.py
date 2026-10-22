"""可点击的投资—因子图谱；节点只显示名称，详情与关系在面板中呈现。"""
import json
from html import escape

CSS = '''
.investment-graph .map-toolbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:14px 0}
.investment-graph button{font:inherit;font-size:13px;padding:7px 12px;border:1px solid var(--line);border-radius:20px;background:var(--sunk);color:var(--fg);cursor:pointer}
.investment-graph button[aria-pressed="true"]{background:var(--obj-soft);border-color:var(--obj)}
.investment-graph .map-viewport{overflow:auto;border:1px solid var(--line);border-radius:12px;background:var(--sunk)}
.investment-graph svg{display:block;width:100%;min-width:690px;height:auto}
.investment-graph .map-node{cursor:pointer;outline:none;transition:opacity .15s}
.investment-graph .map-node rect{stroke-width:1.6;transition:stroke-width .15s}
.investment-graph .map-node:hover rect,.investment-graph .map-node:focus rect,.investment-graph .map-node.selected rect{stroke-width:3}
.investment-graph .map-node.dim{opacity:.8}
.investment-graph .map-edge path{fill:none;stroke:var(--muted);stroke-width:1.2;opacity:.17}
.investment-graph .map-edge.active path{stroke:var(--obj);stroke-width:2;opacity:.9}
.investment-graph .map-edge text{display:none;font:12px var(--f-body);fill:var(--fg);paint-order:stroke;stroke:var(--sunk);stroke-width:5;stroke-linejoin:round}
.investment-graph .map-edge.active text,.investment-graph.show-all .map-edge text{display:block}
.investment-graph .map-detail{margin-top:14px;background:var(--sunk);border:1px solid var(--line);border-radius:12px;padding:18px 20px;min-height:205px}
.investment-graph .map-detail h5{font-size:18px;margin:0 0 8px}
.investment-graph .map-detail p{margin:6px 0}
.investment-graph .map-detail dl{display:grid;grid-template-columns:76px 1fr;gap:8px 14px;font-size:14px;margin:12px 0 0}
.investment-graph .map-detail dt{color:var(--muted)}
.investment-graph .map-detail dd{margin:0;min-width:0;overflow-wrap:anywhere}
.investment-graph .map-detail ul{margin:0;padding-left:18px}
.investment-graph .map-legend{font-size:13px;color:var(--muted);margin:10px 0}
@media(max-width:700px){.investment-graph .map-detail{padding:14px}.investment-graph .map-detail dl{grid-template-columns:60px 1fr;gap:8px}}
'''

JS = '''
<script>
(()=>{
 const root=document.getElementById('factor-overview');if(!root)return;
 const model=JSON.parse(root.querySelector('[data-map-model]').textContent);
 const byId=Object.fromEntries(model.nodes.map(n=>[n.id,n]));
 const panel=root.querySelector('.map-detail');let selected='FactorImplementation';
 const safe=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function show(id){
  selected=id;const n=byId[id],links=model.edges.filter(e=>e[0]===id||e[1]===id);
  const neighbors=new Set([id,...links.flatMap(e=>[e[0],e[1]])]);
  root.querySelectorAll('.map-node').forEach(g=>{g.classList.toggle('selected',g.dataset.node===id);g.classList.toggle('dim',!neighbors.has(g.dataset.node));g.setAttribute('aria-pressed',String(g.dataset.node===id));});
  root.querySelectorAll('.map-edge').forEach(g=>g.classList.toggle('active',g.dataset.from===id||g.dataset.to===id));
  const relationships=links.map(e=>'<li>'+safe(byId[e[0]].title)+' — <code>'+safe(e[2])+'</code> → '+safe(byId[e[1]].title)+'</li>').join('');
  panel.innerHTML='<h5>'+safe(n.title)+' <small>'+safe(n.id)+'</small></h5><p>'+safe(n.meaning)+'</p><dl><dt>示例对象</dt><dd>'+safe(n.instances)+'</dd><dt>属性</dt><dd>'+safe(n.props)+'</dd><dt>关系</dt><dd><ul>'+relationships+'</ul></dd><dt>操作</dt><dd>'+safe(n.actions)+'</dd></dl>';
  root.querySelectorAll('[data-map-pick]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mapPick===id)));
 }
 root.querySelectorAll('.map-node').forEach(g=>{
  g.addEventListener('click',()=>show(g.dataset.node));
  g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();show(g.dataset.node);}});
 });
 root.querySelectorAll('[data-map-pick]').forEach(b=>b.addEventListener('click',()=>show(b.dataset.mapPick)));
 root.querySelector('[data-all-labels]').addEventListener('change',e=>root.classList.toggle('show-all',e.target.checked));
 show(selected);
})();
</script>
'''


def overview(data):
    def n(id,title,x,y,meaning,instances,props,actions,kind='obj',short=None):
        return dict(id=id,title=title,x=x,y=y,meaning=meaning,instances=instances,props=props,actions=actions,kind=kind,short=short or id)
    nodes=[
        n('Industry','行业',110,65,'公司所属的行业分类，与指数是两种独立概念。','Manufacturing：示例制造业','名称；生产应用可另接分类体系与版本','查看行业内公司'),
        n('Company','公司',335,65,'证券的发行主体，也是产品经营和行业归属的主体。','ExampleCo：示例制造公司','公司名称','查看发行证券、产品及行业'),
        n('Product','产品',560,65,'公司生产或销售的产品；事件也可以涉及产品。','ProductA：示例制造产品','产品名称','查看所属公司'),
        n('Event','事件',795,65,'事件可以涉及公司，也可以提及具体产品；不同事件记录各自适用的关系。','Dividend5：StockA 第 6 月分红；ProductUpdate：同一公司产品更新公告','时间设计：valid_time、announce_time、knowledge_time；业务字段随类型记录，如分红金额 5 元','读取分红用于复权；沿公告查看涉及的公司与产品',kind='evt'),
        n('DataVendor','数据商',1020,65,'提供研究输入数据的来源，在实现配置中明确记录。','JY / TS：模拟数据商配置','数据商标识与名称','按来源筛选实现'),
        n('Fund','基金',110,225,'基金可以持有证券、跟踪指数，与管理研究策略的组合区分。','FundA：示例指数基金','名称；持仓与跟踪基准以关系保存','查看持有证券与跟踪指数'),
        n('Security','证券',335,225,'行情、因子结果、信号和持仓共同关联的投资标的。','StockA：示例 A 股 SEC-A','证券 ID、名称','沿结果查看配置与行情版本'),
        n('PriceVersion','行情版本',560,225,'同一证券的同一条价格记录可以有多次修订，各自有可知时间。','PriceV1 / PriceV2','末价 117.926854 / 119；可知时间','按研究时点选版本',short='Price version'),
        n('AdjustmentMethod','复权方式',795,225,'处理分红前价格的方法，与数据商、函数版本一起明确计算口径。','RatioAdj：等比；DiffAdj：等差','复权方法标识','由计算函数按配置执行',short='Adjustment'),
        n('FactorImplementation','计算实现',1020,225,'可独立管理的一套指标计算规范，不等于执行代码的函数。','RSTR_JY / RSTR_TS','初始 C1：JY 等比、TS 等差；函数版本 simple_momentum_v1','校验配置、比较结果、修订为 C2',short='Implementation'),
        n('EquityIndex','指数',110,415,'按编制规则组织证券集合，可作为基金或组合的基准。','BroadIndex：示例宽基指数','指数名称；本例成分为固定模拟背景','查看成分、关联基金与组合',short='Index'),
        n('Portfolio','组合',335,415,'把持有证券、研究候选与基准放在同一管理对象下。','PortfolioA：示例研究组合','名称；持仓与基准以关系保存','查看研究候选及订单草稿',kind='act'),
        n('Signal','信号',560,415,'把因子结果按明确规则转成研究候选，保留来源结果与规则版本。','SignalA：StockA 的观察候选','规则 momentum_watch_v1：简单动量 > 20%；状态为观察候选','生成候选，追溯 RES-1，为组合形成草稿',kind='act'),
        n('FactorObservation','因子结果',795,415,'某只证券在某个研究时点、按某套配置算出的具体数值。','RES-1 / RES-2 / RES-3 等','证券、实现、配置版本、价格版本、数值；RES-1='+f"{data['values']['jy']:.6%}",'比较结果，反查计算依据',short='Factor value'),
        n('FactorDefinition','指标定义',1020,415,'定义要衡量什么，统一不同实现所指向的指标含义。','RSTR：价格类基础指标；归属动量大类 / 风格因子','指标标识与定义；PriceDescriptor 是它的子类','查找实现该指标的全部配置',short='Factor'),
        n('Order','订单',335,610,'将研究候选连接到组合执行意图。本例只产生待人工决策的草稿。','OrderDraft：StockA 研究草稿','状态：研究草稿，待人工决策','查看来源信号与目标组合；不发送交易指令',kind='act'),
        n('Researcher','研究员',560,610,'研究证券并维护计算规范。承接参考图中的 Analyst 研究角色。','X研究员','统一研究对象 ID 与计算口径','查询、试算、提交配置修订'),
        n('ResearchRun','研究运行',795,610,'记录由谁、在什么研究时点进行计算，串起运行和结果。','RUN-RES-1 等','研究时点、发起研究员','按时点取数并重算',short='Research run'),
    ]
    # 谓词与实际 RDF 一致；屏幕上使用短中文关系名，面板展示完整谓词。
    edges=[
        ('Company','Industry','inIndustry','所属行业'),('Security','Company','issuedBy','发行主体'),
        ('Company','Product','sells','销售'),('Fund','Security','holds','持有'),
        ('Fund','EquityIndex','tracks','跟踪'),('Security','EquityIndex','memberOf','属于成分'),
        ('Portfolio','Security','holds','持有'),('Portfolio','EquityIndex','benchmarkedTo','基准'),
        ('Event','Security','forSecurity','所属证券'),('Event','Company','about','涉及公司'),
        ('Event','Product','mentions','提及产品'),('PriceVersion','Security','forSecurity','行情属于'),
        ('Researcher','Security','covers','研究'),('Researcher','FactorImplementation','maintains','维护'),
        ('FactorImplementation','FactorDefinition','implements','实现'),('FactorImplementation','DataVendor','vendor','数据来源'),
        ('FactorImplementation','AdjustmentMethod','adjustment','采用复权'),
        ('FactorObservation','FactorImplementation','calculatedBy','计算实现'),
        ('FactorObservation','Security','forSecurity','所属证券'),('FactorObservation','PriceVersion','usedPriceVersion','输入版本'),
        ('FactorObservation','ResearchRun','generatedBy','运行生成'),('ResearchRun','Researcher','requestedBy','发起者'),
        ('Signal','FactorObservation','derivedFrom','来源结果'),('Signal','Security','forSecurity','指向证券'),
        ('Signal','Portfolio','proposedFor','研究候选'),('Order','Signal','basedOn','依据'),
        ('Order','Portfolio','forPortfolio','目标组合'),('Order','Security','forSecurity','目标证券'),
    ]
    byid={x['id']:x for x in nodes}
    svg='<defs><marker id="invest-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="var(--muted)"/></marker></defs>'
    for i,(src,dst,predicate,label) in enumerate(edges):
        a,b=byid[src],byid[dst];dx,dy=b['x']-a['x'],b['y']-a['y']
        scale=min(74/abs(dx) if dx else 999,30/abs(dy) if dy else 999)
        x1,y1=a['x']+dx*scale,a['y']+dy*scale
        x2,y2=b['x']-dx*scale,b['y']-dy*scale
        # 长斜边略弯曲；标签仅显示选中节点的邻接关系。
        bend=0 if dx==0 or dy==0 else (34 if i%2 else -34)
        cx,cy=(x1+x2)/2+bend,(y1+y2)/2-bend
        tx,ty=(x1+2*cx+x2)/4,(y1+2*cy+y2)/4-7
        path=f'M{x1},{y1} Q{cx},{cy} {x2},{y2}'
        if predicate == 'maintains':
            path='M560,639 L560,653 L1112,653 L1112,225 L1094,225'
            tx,ty=1100,505
        elif src == 'Order' and dst == 'Security':
            path='M261,610 L238,610 L238,225 L261,225'
            tx,ty=228,535
        elif src == 'Event' and dst == 'Company':
            path='M795,36 L795,12 L335,12 L335,36'
            tx,ty=565,29
        svg+=f'<g class="map-edge" data-from="{src}" data-to="{dst}"><path marker-end="url(#invest-arrow)" d="{path}"/><text x="{tx}" y="{ty}" text-anchor="middle">{label}</text></g>'
    for item in nodes:
        x,y,kind=item['x'],item['y'],item['kind']
        svg+=f'<g class="map-node" data-node="{item["id"]}" tabindex="0" role="button" aria-label="{item["title"]} {item["id"]}" aria-pressed="false"><rect x="{x-74}" y="{y-29}" width="148" height="58" rx="17" fill="var(--{kind}-soft)" stroke="var(--{kind})"/><text x="{x}" y="{y-3}" text-anchor="middle" fill="var(--fg)" font-size="15" font-weight="700">{item["title"]}</text><text x="{x}" y="{y+16}" text-anchor="middle" fill="var(--muted)" font-size="12">{item["short"]}</text></g>'
    model=json.dumps(dict(nodes=nodes,edges=edges),ensure_ascii=False).replace('<','\\u003c')
    return '''<figure class="fig investment-graph" id="factor-overview"><figcaption><b>A 股投资与因子研究：一张相连的本体图谱</b></figcaption>
<p class="map-legend">点击节点查看定义、属性、关系与示例对象。蓝色：领域对象；琥珀色：事件；绿色：信号、组合与执行意图。选中节点后突出显示相关关系。</p>
<div class="map-toolbar"><button type="button" data-map-pick="Security">看投资对象</button><button type="button" data-map-pick="FactorImplementation">看因子口径</button><button type="button" data-map-pick="Signal">看信号与组合</button><label><input type="checkbox" data-all-labels> 显示全部关系名</label></div>
<div class="map-viewport"><svg viewBox="0 0 1130 665" role="group" aria-label="可点击的投资与因子本体图谱">'''+svg+'''</svg></div><div class="map-detail" aria-live="polite"></div>
<p class="cap">图中是对象类型及其关系；面板中的具体对象属于同一份模拟研究数据。行业与指数分别建模。因子结果可追到实现和输入版本，也可继续连接信号、组合与订单草稿。</p><script type="application/json" data-map-model>'''+model+'</script></figure>'
