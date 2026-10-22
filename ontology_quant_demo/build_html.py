"""以只读主稿为母版生成单文件；只写新 HTML，原稿与入门介绍均不修改。"""
from pathlib import Path
import re,json,html,shutil
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
source=BASE/'reference/Palantir本体论与量化事件驱动.html'
target=BASE/'ontology-quant-roadshow.html'
esc=html.escape
src=source.read_text()
parts=re.split(r'(?=<h2 id=")',src)
head=parts[0]; sections={re.search(r'id="([^"]+)"',p).group(1):p for p in parts[1:]}
# 第 11 章之后的 footer/script 单独保留。
limits=sections['limits']; footer_at=limits.index('<div class="foot"')
end=limits[footer_at:];sections['limits']=limits[:footer_at]
js=end[end.index('<script>'):]
def code(s):return '<pre><code>'+esc(s.strip())+'</code></pre>'
def detail(title,body):return '<details><summary>'+title+'</summary>'+body+'</details>'
def table(headers,rows):return '<div class="tbl"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def track(quant,equity):return '<p data-track-only="quant">'+quant+'</p><p data-track-only="equity">'+equity+'</p>'
def conclusion(s):return '<div class="callout takeaway"><b class="h">一句话结论</b>'+s+'</div>'
def heading(id,n,title,one):return f'<h2 id="{id}"><span class="n">{n:02}</span>{title}</h2>'+conclusion(one)
def output(name,title='查看真实运行输出'):
 text=(ROOT/'outputs'/name).read_text()
 return detail(title, f'<pre class="demo-output" data-output="{name}"><code>'+esc(text)+'</code></pre>')
def diagram(items,caption):return '<div class="fig"><div class="flow">'+''.join('<span>'+x+'</span>' for x in items)+'</div><div class="cap">示意 · '+caption+'</div></div>'
# 将原 01 的技术栈和开放世界段移至 02。
what=sections['what'];a=what.index('<h3>学术血缘');b=what.index('<h3>本体的招牌能力')
stack=what[a:b];what=what[:a]+'<p>语言栈与开放世界假设，详见<a href="#language">第 02 章</a>。</p>'+what[b:]
what=what.replace('做数据平台，三个系统各有一张叫 <code>customer</code> 的表：CRM 里指签过合同的公司，计费系统里指付款账户，客服系统里指打过电话的个人——同名不同义。','做量化研究，同叫“12 个月动量”或“归母净利润”，不同数据源、不同团队可能使用不同的窗口、复权或财报版本——同名不同义。')
what=what.replace('人靠上下文就能分辨，机器做不到。','人会借助上下文分辨，机器也需要明确的语义依据。')
what=what.replace('第 04 节那张图谱里，节点类型与边的定义是 T-Box，你点开的每个具体节点是 A-Box。','第 06 章图谱展示的是对象类型与关系（T-Box）；示例中的 RSTR_JY、V1 等具体对象与事实属于 A-Box。')
what=what.replace('某证券被调入沪深300 → 它是证券 → 必有收盘价序列','某只沪深300成分股是股票 → 股票是证券 → 它是证券；能否查到价格由数据校验负责')
what=what.replace('一条 <code>supplies_to</code> 边的两端必须是 Company，抽取映射出错立刻暴露','若 supplies_to 的定义域和值域为 Company，会推出两端是 Company；这并不会自动拒绝错误实体，需再用互斥公理或 SHACL 检查')
what=what.replace('供应链冲击的多跳传导，本质就是把“传递属性”当策略用','composedOf 的多级组成关系可设为传递；供应链冲击则由程序逐跳计算，不能把 supplies_to 直接当作可传递的供应关系')
what=what.replace('任何本体——无论用 OWL 写还是用 ClickHouse + Python 自建——都由四类要素组成。','本文用四类要素理解本体；OWL 形式化表达其逻辑，自建栈则以模型、表与程序对应实现。')
what=what.replace('<h3>四类构成要素',track('定义、实例、关系、公理分别解决“是什么、是哪一个、怎么连接、能推出什么”。','像建立研究框架：先定分类，再放公司或指标，连上关系，最后写清判断依据。')+'<h3>四类构成要素')
what+= '<div class="callout"><b class="h">另一种常见讲法：本体 = 业务地图</b><p>入门介绍把本体比喻为“有统一名称、关系和规则的业务地图”，适合先建立直觉。<br>这个比喻本身没有展开经典定义中的“形式化”和“共享”，也没有解释与普通 E-R 图的差别。<br>本稿采用 Gruber / Studer 定义加四要素，继续说明机器如何推理。</p></div>'
what=what.replace('</h2>','</h2>'+conclusion('本体把共同认可的概念、关系与规则写成机器可读、可推理的明确约定。')+track('关注语义口径与公理，使跨表、跨团队的数据具有可比较含义。','先统一“我们研究的是什么”，再把公司、财报、观点连进同一套研究框架。'),1)
# 第二章。
language=heading('language',2,'语言栈详解：从名字到推理、校验与查询','同一份因子数据，先有名字和事实，再有逻辑；推理与查漏是两项工作。')
language+=track('沿同一组因子元数据逐层增加表达能力；真实因子值留到 SQL/Python 层计算。','像研究档案：先给资料编号，再列清关系，随后统一判断规则，最后检查缺项、查找证据。')
language+=stack.replace('没写出来的事只是“未知”，不等于假','没写出来的事只是“未知”，不等于假').replace('数据里没有李四的部门，推理机会认为他','若已声明每个员工至少属于一个部门，而李四是员工却没有部门数据，推理机会认为他')
language+='<h3>同一个案例：因子定义与实现分开</h3>'
language+=diagram(['Value → BookToPrice → BTOP','Momentum → MomentumFactor → RSTR / HALPHA','描述子 ← implements ← 数据源实现'],'箭头是 composedOf 组成关系，不是子类；只画 CNE6 中本例使用的分支。')
language+='<p>CNE6 第 3 页确认两个大类归属，第 13、18 页解释描述子。<code>MomentumFactor</code> 是为消歧自定义的标识；<code>BTOP</code> 是本例缩写（国泰君安报告也使用），CNE6 该页标题写 Book-to-Price。</p>'
language+=table(['实现','描述子','数据商（mock）','复权','PIT','用途'],[
['RSTR_JY','RSTR','聚源','等比','—','正常配置'],['RSTR_TS','RSTR','天软','等差','—','比较口径'],['RSTR_LEGACY','RSTR','天软','缺失','—','查漏'],['BTOP_JY_PIT','BTOP','聚源','—','true','自动归为 PIT'],['BTOP_TS_LATEST','BTOP','天软','—','false','明确非 PIT'],['BTOP_TEAM_X','BTOP','聚源','—','缺失','查漏']])
language+='<p class="callout">数值 Demo 采用<strong>调整后末价 ÷ 初价 − 1</strong>的简单动量，保留 RSTR_JY / RSTR_TS 作为教学 ID，<strong>不复刻 CNE6 RSTR</strong>，不代表聚源或天软的真实算法。HALPHA 仅展示术语归属，没有实现数值计算。</p>'
language+=detail('CNE6 原定义与简化公式的区别','<p>CNE6 RSTR 使用 252 日对数超额收益与 126 日半衰期，再对滞后 11 日的 11 日窗口取平均；HALPHA 来自与 HBETA 相同的时序回归截距，再作相同滞后平均。HBETA 使用 504 日窗口、252 日半衰期和四日聚合收益。简单价格比不含这些步骤。Book-to-Price 使用最近披露普通股账面权益与当期市值。来源：用户提供 CNE6 第 13、17、18 页。</p>')
layer_specs=[
('IRI：给同一个概念同一个名字','IRI 是跨系统约定的唯一标识；q: 是本例命名空间。','相当于统一的档案编号：同名不保证同物，同一编号才表示共同约定的对象。','@prefix q: <https://example.org/quant#> .\n# q:RSTR 是描述子；q:RSTR_JY 是实现；q:JY 是数据商。','能稳定指认对象；仅有名字还不知道它是什么。'),
('RDF：把事实连成三元组','RDF 用主语、谓语、宾语记录事实；Turtle 是它的一种书写格式。','相当于写“这套动量来自这个数据商，并采用这种复权方式”。','q:RSTR_JY q:implements q:RSTR ;\n    q:vendor q:JY ; q:adjustment q:RatioAdj .','能连接事实；尚未规定主语类型、不同取值或逻辑规则。'),
('RDFS：用类与属性推断基本类型','domain/range 是推理依据，不是数据库式外键或输入验证器。','看到“甲实现了一个描述子”，按约定就知道甲属于“实现”；但这不代表资料已合规。','q:PriceDescriptor rdfs:subClassOf q:Descriptor .\nq:Descriptor rdfs:subClassOf q:FactorDefinition .\nq:implements rdfs:domain q:FactorImplementation ;\n             rdfs:range q:FactorDefinition .','能推出 RSTR_JY 是 FactorImplementation；不能表达本例的互斥、自动分类、函数属性和组成传递。')]
for title,quant,equity,snippet,ending in layer_specs:
 language+='<h3>'+title+'</h3>'+track(quant,equity)+code(snippet)+'<p>'+ending+'</p>'
language+=output('owl_demo_01_layers.txt','实际运行：相同数据每层新增了哪些业务事实')
language+='<h3>OWL：把规则写成逻辑公理</h3>'+track('本例使用 OWL 2 DL 表达类限制，用 HermiT 验证；owlrl 只负责规则闭包与教学对照。','不仅写“有这种关系”，还写“满足这些条件就属于这一类”“哪些说法不能同时成立”。')
language+='<p>OWL（2004）后发展出 OWL 2（2009）。OWL 2 DL 以描述逻辑为基础，在其语法及全局限制内推理可判定；这不意味着任意 OWL Full 图都可判定，也不保证大型模型很快。以下为同一份本体的 Turtle 与 Manchester 写法。</p>'
axioms=[
('1. 个体互不相同','[] a owl:AllDifferent ; owl:distinctMembers (q:RatioAdj q:DiffAdj q:NoAdj) .\n[] a owl:AllDifferent ; owl:distinctMembers (q:JY q:TS) .','DifferentIndividuals: q:RatioAdj, q:DiffAdj, q:NoAdj\nDifferentIndividuals: q:JY, q:TS','不同名字不自动等于不同个体，必须明确区分，才能据此检出矛盾。'),
('2. 函数属性','q:adjustment a owl:ObjectProperty, owl:FunctionalProperty .\nq:vendor a owl:ObjectProperty, owl:FunctionalProperty .\nq:usesPIT a owl:DatatypeProperty, owl:FunctionalProperty .','ObjectProperty: q:adjustment\n  Characteristics: Functional\nObjectProperty: q:vendor\n  Characteristics: Functional\nDataProperty: q:usesPIT\n  Characteristics: Functional','最多一个值；注入 RatioAdj 后，RSTR_TS 的两个明确不同取值与函数性矛盾。'),
('3. 类互斥','q:FactorDefinition owl:disjointWith q:FactorImplementation .','Class: q:FactorDefinition\n  DisjointWith: q:FactorImplementation','同一个个体不能既是定义又是实现；名称相近不代表建模角色相同。'),
('4. 传递属性','q:composedOf a owl:TransitiveProperty .\nq:Value q:composedOf q:BookToPrice .\nq:BookToPrice q:composedOf q:BTOP .','ObjectProperty: q:composedOf\n  Characteristics: Transitive','推出 Value composedOf BTOP。组成关系不是 is-a。'),
('5. 逆属性','q:partOf owl:inverseOf q:composedOf .','ObjectProperty: q:partOf\n  InverseOf: q:composedOf','推出 BTOP partOf BookToPrice，并可得到到 Value 的组成血缘。'),
('6. 属性链','q:contributesTo owl:propertyChainAxiom (q:implements q:partOf) .','ObjectProperty: q:contributesTo\n  SubPropertyChain: q:implements o q:partOf','推出 RSTR_JY 贡献到 MomentumFactor 和 Momentum。这个分类血缘还不等于实现已通过质检。'),
('7. 存在限制定义类','q:PriceImpl owl:equivalentClass [ a owl:Class ; owl:intersectionOf (\n q:FactorImplementation [ a owl:Restriction ; owl:onProperty q:implements ;\n owl:someValuesFrom q:PriceDescriptor ]) ] .','Class: q:PriceImpl\n  EquivalentTo: q:FactorImplementation and (q:implements some q:PriceDescriptor)\nClass: q:FundamentalImpl\n  EquivalentTo: q:FactorImplementation and (q:implements some q:FundamentalDescriptor)','RSTR_* 自动归入 PriceImpl，BTOP_* 自动归入 FundamentalImpl。基本面类的 Turtle 只需对应替换类名。'),
('8. 值限制定义类','q:PITImpl owl:equivalentClass [ a owl:Class ; owl:intersectionOf (\n q:FundamentalImpl [ a owl:Restriction ; owl:onProperty q:usesPIT ;\n owl:hasValue true ]) ] .','Class: q:PITImpl\n  EquivalentTo: q:FundamentalImpl and (q:usesPIT value true)\nClass: q:NonPITImpl\n  EquivalentTo: q:FundamentalImpl and (q:usesPIT value false)','true/false 分别归类。EquivalentTo 是充分必要条件；只写 SubClassOf 不会把所有满足条件的个体反向归入该类。'),
('9. 基数限制','q:PriceImpl rdfs:subClassOf [ a owl:Restriction ; owl:onProperty q:adjustment ;\n owl:cardinality "1"^^xsd:nonNegativeInteger ] .','Class: q:PriceImpl\n  SubClassOf: q:adjustment exactly 1','RSTR_LEGACY 没填复权方式也不报矛盾：逻辑允许一个尚未知名的值。它没有违反 OWL 公理，却不满足入库完整性要求。')]
for title,turtle,manchester,meaning in axioms:
 language+=detail(title,code(turtle)+code(manchester)+'<p>'+meaning+'</p>')
language+=detail('some / only / exactly，以及 OWL 2 DL 全局限制',code('implements some PriceDescriptor   # 至少存在一个价格类描述子\nimplements only PriceDescriptor   # 若有实现对象，只能是价格类；并不保证存在\nadjustment exactly 1              # 恰好一个值，不要求该值显式写出')+'<p>composedOf、partOf、contributesTo 属于非简单对象属性，不能加本例这种基数限制；adjustment、vendor 是简单对象属性。usesPIT 是数据属性，可写数据基数限制。完整模型含 exactly 1 等表达，不应把它整体称为 OWL 2 RL 子语言；owlrl 的规则结果不能替代 HermiT 的 DL 一致性结论。</p>')
language+=table(['选择','适合的任务','本例定位'],[['OWL 2 EL / ELK','大规模类层次与存在关系','本例不把复杂公理硬塞进 EL'],['OWL 2 QL','关系库查询改写','关注大 A-Box 的查询'],['OWL 2 RL / owlrl','可物化的规则闭包','推类型后供 SHACL/SPARQL 使用'],['OWL 2 DL / HermiT、Pellet','需要更丰富类表达式与一致性检查','本例使用 HermiT']])
language+=output('owl_demo_02_reason_hermit.txt','实际运行：HermiT 分类、血缘与冲突检测')
language+='<div class="callout warn"><b class="h">开放世界陷阱</b>RSTR_LEGACY 没写 adjustment，OWL 仍一致；BTOP_TEAM_X 没写 usesPIT，既不被判为 PIT，也不被判为 NonPIT。OWL 能发现与公理冲突的陈述，但不能把普通“缺字段”自动当作错误；完整性由 SHACL 检查。</div>'
language+='<h3>SHACL：按推断类型检查显式数据</h3>'+track('先推导 PriceImpl / FundamentalImpl，再检查类型专属字段是否存在。','先分清是价格类还是财务类资料，再检查该交的附件是否交齐。')+code((ROOT/'ontology/shapes.ttl').read_text())
language+='<p>pySHACL 使用 <code>inference="owlrl"</code>，所以 shape 能命中自动推断的类型。它负责检查，不负责计算动量或执行交易。</p>'+output('owl_demo_03_shacl.txt','实际运行：两条缺失字段报告')
language+='<h3>SPARQL：在图中找证据和差异</h3>'+track('查询非 PIT 与校验不通过的实现、属性差异、风格血缘。','可以追问“哪套数据还不能用”“两份结论差在哪”“影响了哪个研究方向”。')+code('SELECT ?impl WHERE {\n { ?impl a q:NonPITImpl }\n UNION { ?r a sh:ValidationResult ; sh:focusNode ?impl }\n}')
language+='<p>本例是小规模元数据图；几十亿行因子值交给列存更合适。通过 PIT 标记和 SHACL 只代表通过本例检查，不证明数据真实无前视，也不证明因子有收益。</p>'
language+=conclusion('OWL 管概念与逻辑，SHACL 管完整性，SPARQL 查关系，ClickHouse 存大量时序，Python 做公式计算。')
# 第三章真实 FIBO 映射。
fibo=heading('fibo',3,'FIBO：金融业不用从零建本体','先复用已核实的金融概念，再补团队自己的因子口径和事件规则。')
fibo+=track('FIBO 用 OWL 发布跨机构金融词汇；共享 IRI 能降低语义映射成本，但不能替代数据清洗。','像共同的金融术语辞典：先沿用公司、股票、指数的行业说法，再补自己研究方法的细则。')
fibo+='<p>EDM Council 维护的金融业务本体，按领域、子领域、模块、本体文件组织，正式版本按季度发布。2026-10-20 核对 GitHub 最新 Release 为 <strong>2026Q2</strong>（7 月 14 日发布），不能仅凭当前季度猜版本。</p>'
fibo+=table(['领域','内容'],[['FND / BE','基础概念 / 法人、股权与控制'],['FBC / SEC / IND','金融业务 / 证券 / 指标与指数'],['CAE / DER','公司行为与事件 / 衍生品'],['LOAN / BP / MD','贷款 / 业务流程 / 市场数据']])
from rdflib import Graph, RDFS, SKOS, URIRef
fg=Graph().parse(ROOT/'fibo/fibo_subset.ttl',format='turtle')
terms=[dict(name=str(iri).rsplit('/',1)[-1],iri=str(iri),label=str(label),definition=str(fg.value(iri,SKOS.definition)),parents=sorted(str(v) for v in fg.objects(iri,RDFS.subClassOf) if isinstance(v,URIRef)),source=str(fg.value(iri,RDFS.seeAlso))) for iri,label in fg.subject_objects(RDFS.label)]
terms.sort(key=lambda t:t['iri']);byname={t['name']:t for t in terms}
use=[('PubliclyHeldCompany','上市公司：q:Company'),('ListedShare','上市股票；Company 与 Security 不混为一物'),('EquityIndex','股票指数；带时间的成分关系在本例扩展'),('CorporateAction','财报更正事件的上位概念'),('Occurrence','通用市场事件上位概念'),('EntityControllingParty','控制方角色；不把控股人与实控人简单画等号'),('isControlledPartyOf','控制关系候选；时间有效性由扩展边管理'),('BrokerageFirm','虚构甲、乙、丙证券的类'),('MarketDataProvider','q:DataVendor 的上位类'),('StatisticalMeasure','q:FactorDefinition 的上位类'),('Formula','实现与处理规范的上位类'),('FinancialRecord','文档、观点、报表版本等金融记录的上位类')]
fibo+=table(['本例用途','已核实类 / 属性','来源'],[[label,'<code>'+name+'</code>',f'<a href="{byname[name]["source"]}">官方 RDF</a>'] for name,label in use])
fibo+=detail('查看完整 IRI、原始定义和命名父类',table(['IRI','官方定义','命名直接父类'],[[f'<a href="{t["source"]}">{t["iri"]}</a>',esc(t['definition']),'<br>'.join(t['parents']) or '—'] for t in terms]))
fibo+='<p>自建扩展：FactorDefinition、Descriptor、FactorImplementation、DataVendor、AdjustmentMethod、ProcessingStep，以及 Document、Claim、StatementVersion。<code>q:</code> 表示教学扩展，不能当成 FIBO 官方类名。</p>'
fibo+='<p>已找到 StatisticalMeasure、Formula、RestrictedShare、Notification 等相近概念；本例另建量化配置与 A 股事件细则。这里只核实相关模块，不作“整个 FIBO 都没有某概念”的绝对判断。FIBO 提供定义，不提供行情、因子数值或投资结论。</p>'
fibo+=detail('Demo 怎样摘取 FIBO','<p>采用 MIREOT 式轻量摘取：只保留用到的 IRI、名称、定义与命名直接父类，不递归导入完整模块或匿名限制。完整来源记录见 <a href="ontology_quant_demo/fibo/VERSION.txt">VERSION.txt</a>；授权保存在 <a href="ontology_quant_demo/fibo/LICENSE">LICENSE</a>。这是教学词汇子集，不等于完整 FIBO 公理的推理结果。</p>')
# 主稿 02/03/04/05 保留并增补。
def renumber(body,number,one):
 body=re.sub(r'(<span class="n">)\d+(</span>)',rf'\g<1>{number:02}\2',body,count=1)
 return body.replace('</h2>','</h2>'+conclusion(one),1)
layers=renumber(sections['layers'],4,'语义层说明有什么，动能层规定怎样操作，动态层用于情景与模型推演。')
blocks=renumber(sections['blocks'],5,'对象与关系描述世界，计算与操作把研究判断接入有权限、有记录的流程。')
blocks=blocks.replace('<th>量化里的对应物</th>','<th>量化里的对应物</th><th>对应 OWL / FIBO 构件</th>')
mapcol={'Object Type':'owl:Class，例如 FIBO ListedShare','Property':'owl:DatatypeProperty / owl:ObjectProperty；时序值可外置','Shared Property':'复用同一属性 IRI','Interface':'近似父类加共享属性；不是语言层面的严格等价','Link Type':'owl:ObjectProperty','Object Set':'类表达式或查询结果，不等同于任意集合','Action Type':'OWL 无对应：OWL 描述世界，不执行写操作','Function':'OWL 无通用计算执行能力；可记录函数规范','Writeback':'OWL 无对应：由应用维护追加版本','自动触发':'OWL 无对应：由任务调度与应用执行','LLM 逻辑 / Agent':'OWL 可提供受控词表，模型调用由应用完成','权限与标记':'由应用鉴权；OWL 公理不等于权限检查','对象客户端':'基于 schema 生成的软件接口，不是 OWL 公理'}
def extra_col(m):
 row=m.group(0)
 for key,value in mapcol.items():
  if re.search(r'<td>(?:<[^>]+>)*'+re.escape(key),row):return row.replace('</tr>','<td>'+value+'</td></tr>')
 return row
blocks=re.sub(r'<tr><td>.*?</tr>',extra_col,blocks,flags=re.S)
graph=renumber(sections['graph'],6,'先画类型与关系蓝图，再把同一编号的真实或模拟对象装进去。')
graph=graph.replace('viewBox="0 0 620 440"','viewBox="0 0 1000 760"')
graph=re.sub(r'(<svg id="og"[^>]*viewBox=")[^"]+',r'\g<1>0 0 1000 760',graph)
graph+='<p>点击节点看字段、链接、操作及 FIBO 映射。此图是类型层蓝图，具体实例见因子和财报 Demo；画在图上不代表本机已实现所有交易操作。</p>'
events=renumber(sections['events'],7,'事件除了发生了什么，还要携带关联对象、信息来源、可知时间与处理状态。')
events+='<div class="callout"><b class="h">MarketEvent 的 FIBO 对应</b>通用市场事件扩展自 FND <code>Occurrence</code>；财报更正可同时归到 CAE <code>CorporateAction</code>。监管事件和市场事件另有 <code>RegulatoryAction</code>、<code>MarketAction</code> 等候选。政策文本不应强行归为公司行为。CAE Action 表示世界中发生的事件；ConfirmEvent 这样的系统 Action 表示应用执行能力，二者不能混同。</div>'
# 第八章：七步法 + 原时间口径 + 核实事实。
pit=sections['pit'];pit=pit[pit.index('</h2>')+5:]
buildmethod=heading('pit',8,'本体构建方法与时间口径','先决定本体要回答什么，再把信息何时可用写进属性与查询规则。')
buildmethod+=track('能力问题约束建模范围；knowledge_time 和关系披露时间属于设计约定，不能回测时临时补。','先问“当时能知道什么”，再建档案；不能拿今天修订的财报替当年的自己做决定。')
buildmethod+=table(['步骤','量化例子'],[['1. 能力问题','决策时点 t 能看到哪一版 2024A 归母净利润？同名描述子差在哪？'],['2. 复用','复用 FIBO 的公司、证券、数据商、金融记录等概念'],['3. 整理术语','把描述子、实现、PIT、复权、财报版本的含义写清楚'],['4. 类层次','价格描述子 / 基本面描述子属于 Descriptor；描述子与因子的组成另用 composedOf'],['5. 属性和约束','定义 usesPIT、knowledge_time、版本键、互斥与完整性要求'],['6. 实例','录入六个因子实现、十份模拟文档、两版真实报表数值'],['7. 验证迭代','HermiT 查一致性，SHACL 查完整性，再运行能力问题验证回答']])
buildmethod+=detail('新手常见的三种错误','<ul><li>把部分当子类：BTOP 是 BookToPrice 的组成描述子，不是 BookToPrice 的子类。</li><li>把实例当类：“沪深300”是指数实例，“等比复权”是复权方式实例。</li><li>过度建模：先覆盖当前三个能力问题，验证后再扩展。</li></ul>')
buildmethod+='<h3>第 5 步就要写清的时间口径</h3>'+pit
buildmethod+='<h3>真实公告：同一报告期，两个可知版本</h3>'
buildmethod+=table(['字段','V1：原 2024 年报','V2：后续更正'],[['公司 / 报告期','至纯科技 603690 / 2024A','同一公司 / 同一报告期'],['归母净利润（元）','23,597,485.84','−135,727,745.57'],['披露日期','2025-04-29','2026-04-30'],['系统可知时刻','教学设为披露日 23:59:59','教学设为披露日 23:59:59'],['关系','FinancialStatement hasVersion V1','V2 supersedes V1']])
buildmethod+='<p>2026-024 公告于 2026-04-30 披露，董事会于 4 月 28 日审议，对 2021–2024 年报表追溯调整，不涉及营业收入。原数见公司 2024 年报第 13 页，更正数见公告第 6 页。<a href="#references">原文链接见参考区</a>。</p>'
buildmethod+='<p>本例调仓时点取 2025-06-03，当时最近完整年报是 2024A；EP 采用 LYR 归母净利润 ÷ 模拟总市值 100 亿元。实际系统应记录接收时间，本例只核实披露日期，日内时刻为保守教学设定。2026-05 的对照查询仍固定 2024A，只检查版本，不能冒充该时点的最新 LYR。</p>'
buildmethod+=diagram(['报告期 2024A','2025-04-29：V1 可知','2025-06-03：决策只能取 V1','2026-04-30：V2 更正 V1'],'V2 改写对同一报告期的认识，但不能倒流回过去的决策时点。')
buildmethod+=detail('2023 年到底哪个口径变号？以及备用公告','<p>更正公告列出的 2023 年归母净利润为 377,277,343.39 → 230,435,442.04 元，仍为正。公司 2025 年报第 9 页另列扣非归母净利润为 102,061,627.39 → −44,780,273.96 元。这个表支持扣非口径变号，不能写成归母变号。</p><p>备用例子康佳集团 2026-04-29 更正公告，第 3、6 页分别列出 2022 年归母净利润约 −14.70 → −17.23 亿元，2024 年约 −32.96 → −37.26 亿元。这里只作为版本管理的另一实例，不作公司评价。</p>')
buildmethod+='<h3>同样要保留时点的其他数据</h3>'+table(['数据','应记录的内容'],[['前复权历史价格','基准日和因子版本；同一等比复权下价格比不变，但绝对价格及混用版本仍需核对'],['指数成分','当时披露的成员、生效和剔除日期'],['供应链 / 股东关系','关系有效区间、披露时间和后续修订'],['模型抽取','extractor_version、抽取时间、当时可用词表及证据']])
# 第九章：新案例 + 母版七案例折叠。
cases=heading('cases',9,'三个新案例，以及主稿七个事件策略案例','先把口径、来源与时间对齐，再谈信号；本体本身不保证投资收益。')
cases+='<article class="case" id="case-a"><h3>案例 A：同名因子，做到全局统一</h3>'
cases+=diagram(['定义 RSTR','实现 RSTR_JY / RSTR_TS','P1：去极值 → 标准化 → 残差化','onto.factor_value + knowledge_time'],'公式、配置、流水线与表通过 ID 连接；独立截面数据用来演示流水线。')
cases+='<ol class="steps"><li><b>事件：</b>同一个描述子在两套数据配置下数值不一致。</li><li><b>本体结构：</b>比较 implements、vendor、adjustment、functionVersion、pipeline；RSTR_JY / TS 同时有数据商标签与复权配置差异。</li><li><b>信号：</b>本例控制原始行情、分红、公式相同，计算差异来自复权；NonPITImpl 或 SHACL 失败的配置被列为不可直接回测。</li><li><b>执行 / 风控：</b>真实流水线先校验，再计算入表；本 Demo 故意保留坏样本用于演示，不接交易系统。</li></ol>'
cases+=track('任何结果都应追到定义、实现和函数版本。这里的十二只股票截面是独立 mock 输入，不声称由单只股票动量推导。','当两位研究员给出不同结果，可以逐项核对“数据从哪来、怎么算、做过哪些处理”，避免只争论一个数字。')
cases+=output('sql_demo_04_factor_diff.txt','实际计算：两种复权的动量差异与处理流水线')
cases+=detail('处理方法的来源与教学选择','<p>国泰君安报告第 7–8 页比较 3σ 与中位数去极值，并选用中位数法和普通标准化；第 25–26 页讨论组合行业与风格中性约束。本 Demo 自行选择 3×MAD 截尾、等权 Z-score、行业与对数市值 OLS 残差化，仅展示流水线有顺序、有版本。它不是报告的组合权重优化复刻。</p>')+'</article>'
cases+='<article class="case" id="case-b"><h3>案例 B：卖方消息与会议纪要</h3>'+diagram(['Document：原文 + 来源 + 可知时间','asserts → Claim：公司 / 指标 / 期间 / 数值','about → Event：保留所有转述来源'],'10 份文档、3 家虚构券商、2 家虚构公司，包含四类文档。')
cases+='<ol class="steps"><li><b>事件：</b>群点评、电话会、调研纪要、深度报告反复讨论同一经营变化。</li><li><b>本体结构：</b>Document 保存原文、分析师、发布时间；Claim 指向规范公司、指标、报告期、事件。</li><li><b>信号：</b>按确认后的 Event ID 归并转述；按同公司/指标/期间/单位比较数值；按 knowledge_time 排首发。</li><li><b>执行 / 风控：</b>2.0 亿元与 2.8 亿元的冲突交人工核对，不让模型自行选“正确值”；保留证据再确认。</li></ol>'
cases+=track('用同一图做去重、冲突和 lead_ratio；本例各券商覆盖 3 个事件，各首发 1 个，不能据此推断预测能力。','可以分清“同一消息被转述三次”与“三份独立证据”，也能找出谁先说、谁说法不同。')
cases+='<p><b>AI 在哪里：</b>实际应用可让 LLM 把原文映射到已有 Company / Metric 词表，再审核。本 Demo 的三元组由人工标注，不调用 LLM、不使用 API Key；去重后的事件身份是已确认输入，OWL 不会自动判断两段自然语言是不是同一事件。</p>'
cases+=output('owl_demo_04_sparql.txt','实际查询：配置差异、去重、数值冲突与首发比例')+'</article>'
cases+='<article class="case" id="case-c"><h3>案例 C：财报更正事件进入研究流程</h3>'+diagram(['抽取：公告与报表数值','确认：报告期 / 指标 / 版本','生成股票池复核标记','复盘：action_log 留痕'],'真实公告事实 + 教学工作流；风险标记是自定义研究规则，不是对公司的投资评价。')
cases+='<ol class="steps"><li><b>事件：</b>2026-04-30 财报更正改变了 2024A 归母净利润。</li><li><b>本体结构：</b>同一 FinancialStatement 挂 V1 / V2，更正事件关联 V2，V2 supersedes V1。</li><li><b>信号：</b>教学规则把更正事件列为需人工复核的风险事项；历史 EP 仍按历史可知版本计算。</li><li><b>执行 / 风控：</b>本地 action_log 记录四步处理，没有真实下单；符号变化不等于策略收益或未来走势。</li></ol>'
cases+=track('可复现版本选择，避免把事后 V2 泄漏进 2025 年决策；动作与数据版本同时留痕。','回到当年的研究现场，只看当时的财报；今天收到更正，再触发今天的复核。')
cases+=output('sql_demo_02_asof.txt','实际运行：EP 符号差异、版本保留与动作记录')+'</article>'
old=sections['cases'];old=old[old.index('</h2>')+5:]
old=re.sub(r'<div class="case" id="(c\d)">\s*<h3>(.*?)</h3>',lambda m:f'<details class="case original-case" id="{m[1]}"><summary>主稿{m[2]}</summary>',old)
# 每个 case 的结尾：利用下一 case / 汇总标题定位，避免误替换图内部 div。
old=re.sub(r'</div>\s*(?=<details class="case original-case"|<h3>七个案例的共同模式)', '</details>\n',old)
# 在原七例后保留汇总表始终可见；正文默认折叠。
old=old.replace('公司股价随后跌停。','本例仅引用公告事实，不用后续股价解释公告。')
old=old.replace('宣布到生效期间股价明显抢跑，生效后又有所回落。','这里引用宣布与生效日期，价格冲击属于待验证的研究假设。')
old=old.replace('歌尔的上游供应商       (supplies_to 正向)','歌尔的上游供应商       (supplies_to 反向)')
old=old.replace('（下限权重为 0 或降低上限）','（禁买/排除时上限权重为 0，或适当降低上限）')
# 关联 FIBO 的注记加入各折叠案例，不替换研究设计。
case_notes={1:'公司使用 PubliclyHeldCompany；业绩预告分类与 SUE 为自建扩展。',2:'公司使用 PubliclyHeldCompany；带时间与营收权重的 supplies_to 为自建扩展。公告原文：<a href="https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=8657430">歌尔风险提示公告（转载全文）</a>。',3:'指数使用 EquityIndex；股票使用 ListedShare；调样时间边为自建扩展。<a href="https://oss-ch.csindex.com.cn/static/html/csindex/public/uploads/indices/detail/files/zh_CN/000300_Index_Methodology_cn.pdf">沪深300编制方案</a>；<a href="https://press.spglobal.com/2020-11-30-S-P-Dow-Jones-Indices-Announces-Implementation-of-Teslas-Addition-to-S-P-500">S&P 官方公告</a>。',4:'RestrictedShare 是相近证券概念；A 股解禁、减持规则需自建时间与事件约束。',5:'券商使用 BrokerageFirm；预测质量与 lead_ratio 是自建分析指标。',6:'控制方可复用 EntityControllingParty；需识别具体法律/事实控制角色和有效期。',7:'金融记录可复用 FinancialRecord；Product / Concept / 受控抽取关系为自建扩展。'}
for n,note in case_notes.items():
 old=re.sub(r'(<details class="case original-case" id="c'+str(n)+r'">.*?</summary>)',lambda m:m[0]+'<p class="source-note">FIBO 映射：'+note+'</p>',old,count=1,flags=re.S)
cases+='<h3>保留主稿的七个案例</h3>'+old
# 第十章留原实现 + 纠正表/SQL。
build=renumber(sections['build'],10,'语义与计算分层：OWL 推类型，SHACL 查漏，ClickHouse 按时点取数，Python 计算。')
build=build.replace('自建最小实现：ClickHouse + Python','本体用什么做：OWL 版与 ClickHouse 版')
build=build.replace('用自己的栈即可完整复现','用自己的栈即可实现本文的核心建模与查询模式')
build=build.replace('ReplacingMergeTree(knowledge_time)','MergeTree').replace('ORDER BY (event_type, event_id);','ORDER BY (event_type, event_id, knowledge_time);')
# 用 Demo 已运行的版本筛选 SQL 替换原先未取最新版的核心查询。
prop=(ROOT/'sql_demo/03_propagate.py').read_text();sql=prop.split('sql=f"""')[1].split('"""')[0].replace('{asof}', '2025-06-03 09:30:00')
a=build.index('<h3>按时点');b=build.index('<h3>通用事件研究',a)
build=build[:a]+'<h3>按时点做一阶传导（主稿案例 2）</h3><p>原方案保留 event / link / action_log 三张表，但 event 改成追加保留版本。查询先取时点内每个事件的最新版本，再关联当时已披露且有效的边。</p>'+code(sql)+output('sql_demo_03_propagate.txt','实际运行：排除未来事件和关系')+build[b:]
build+= '<h3>两种实现怎样分工</h3>'+table(['需求','工具','Demo 入口'],[['概念共享、自动归类、矛盾检测','OWL 2 DL + HermiT','owl_demo/02_reason_hermit.py'],['显式字段与类型校验','SHACL + owlrl','owl_demo/03_shacl.py'],['元数据关联查询','SPARQL','owl_demo/04_sparql.py'],['海量时序与 as-of','ClickHouse / 本地 chDB','sql_demo/02_asof.py'],['动量、截尾、标准化、残差化','Python','sql_demo/04_factor_diff.py'],['写操作与审计','应用 Action + action_log','本地教学流程，非真实交易']])
build+=code('cd ontology_quant_demo\n./run_all.sh\n# 如需在结果更新后重新生成页面：\n.venv/bin/python build_html.py')
build+='<p>OWL 管 T-Box 与少量元数据 A-Box，ClickHouse 管大量时序 A-Box，SHACL 守门，Python 计算。不做逻辑推理时，可在自建栈中用 Pydantic 实施输入校验；它不会自动提供 OWL 的开放世界、等价类分类或逻辑一致性语义。</p>'
build+=detail('查看本体与 SQL 的完整文件', '<p><a href="ontology_quant_demo/ontology/quant_ext.ttl">quant_ext.ttl</a> · <a href="ontology_quant_demo/ontology/shapes.ttl">shapes.ttl</a> · <a href="ontology_quant_demo/sql_demo/01_schema.sql">01_schema.sql</a> · <a href="ontology_quant_demo/README.md">安装运行与边界</a></p>'+code((ROOT/'ontology/quant_ext.ttl').read_text()))
limits=renumber(sections['limits'],11,'本体让研究过程更清楚、更可复现，但数据、模型与策略风险仍需单独验证。')
limits+= '<ul><li><b>OWL 的计算代价：</b>只在元数据上使用必要的表达能力；大型分类任务考虑 EL，规则物化考虑 RL，数据库查询改写考虑 QL，不能任意删公理后宣称语义不变。</li><li><b>FIBO 按需摘取：</b>本例不递归 imports；MIREOT 式子集只承担本文约定的词汇复用，不证明已满足整个金融行业的建模要求。</li></ul>'
# 封面与样式沿用母版。
head=head.replace('<html lang="zh-CN">','<html lang="zh-CN" data-track="quant">').replace('<title>本体论与事件量化</title>','<title>本体论 × 量化事件驱动 · 路演底稿</title>')
a=head.index('<header class="hero">');head=head[:a]+'''<header class="hero" id="cover"><div class="eyebrow">00 · Ontology · Quant Research · OWL / ClickHouse</div>
<h1>把口径写成规则，<br>让事件研究<em>有据可查</em></h1>
<p class="lede">从主稿的类、关系与操作出发，进一步看懂 OWL、FIBO，以及同一份数据如何推理、校验、按时点查询。</p>
<div class="callout"><b class="h">教学数据说明</b>因子实现、聚源/天软配置、行情、因子值、卖方文档、券商与示例公司均为 mock；明确标出的真实公告仅陈述已核对事实。图表是示意，程序输出是真实运行的教学结果，不是策略业绩。</div>
'''+track('阅读路径：01–03 概念与语言 → 04–08 建模与时间 → 09 案例 → 10 本地代码。默认量化版，细节与代码可展开。','阅读路径：先看每章结论与图，再看三个案例。权益版使用同一套数据，只换解释方式；代码和输出保留在折叠区。')+'</header>'
nav_items=[('what','本体论是什么'),('language','语言栈详解'),('fibo','FIBO 金融词汇'),('layers','三层结构'),('blocks','构件逐个讲'),('graph','投资本体图谱'),('events','事件作为对象'),('pit','构建与时间口径'),('cases','案例'),('build','OWL 与 ClickHouse'),('limits','边界与风险')]
head=re.sub(r'<ol>.*?</ol>','<ol>'+''.join(f'<li><a href="#{id}">{label}</a></li>' for id,label in nav_items)+'</ol>',head,count=1,flags=re.S)
head=head.replace('<button class="themebtn" id="themeBtn" type="button">切换深/浅色</button>','<div class="controls"><button class="themebtn" id="themeBtn" type="button">切换深/浅色</button><button class="themebtn" id="trackBtn" type="button" aria-label="切换量化版与权益版">量化版 · 切换权益版</button></div><p class="source-note">单文件 · 支持离线阅读<br><a href="#references">参考与核实来源</a></p>')
style='''
html[data-track="quant"] [data-track-only="equity"],html[data-track="equity"] [data-track-only="quant"]{display:none!important}
details{border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:12px 0;background:var(--surface)}
summary{cursor:pointer;font-weight:700;color:var(--obj)} details[open]>summary{margin-bottom:14px}
details pre{max-height:640px;overflow:auto} .demo-output{font-size:12.5px;white-space:pre-wrap;overflow-wrap:anywhere}
.takeaway{border-left:4px solid var(--obj);background:var(--obj-soft)}
.flow{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.flow span{padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--sunk);flex:1;min-width:140px;font-size:13px}
.flow span+span:before{content:'→ ';color:var(--obj);font-weight:700}.controls{display:flex;flex-wrap:wrap;gap:6px}.controls button{margin-top:10px}
nav.toc .source-note a::before{content:none}.source-note{font-size:12px;color:var(--muted);margin-top:10px}td{overflow-wrap:anywhere}a{color:var(--obj)}
.graphwrap{grid-template-columns:minmax(0,1fr)}#nodeinfo{min-height:160px}g.node:focus rect,g.node:hover rect,g.node.sel rect{stroke-width:3}
.edge-label{display:none;paint-order:stroke;stroke:var(--surface);stroke-width:5px;stroke-linejoin:round}.edge-label.active{display:block}
#og{min-width:760px}.foot li{margin-bottom:8px}.original-case summary{font-size:17px}
@media print{nav.toc,.controls{display:none}.wrap{display:block;max-width:none}details{break-inside:avoid}body{font-size:12px}}
'''
head=head.replace('</style>',style+'</style>')
# 保留主题、图谱选择和 CAR 图 JS，扩展节点与展示字段。
track_js='''
  var trackBtn=document.getElementById('trackBtn');
  function setTrack(t){root.setAttribute('data-track',t);trackBtn.textContent=t==='quant'?'量化版 · 切换权益版':'权益版 · 切换量化版';trackBtn.setAttribute('aria-pressed',String(t==='equity'));}
  try{setTrack(localStorage.getItem('onto-track')==='equity'?'equity':'quant');}catch(e){setTrack('quant');}
  trackBtn.addEventListener('click',function(){var t=root.getAttribute('data-track')==='quant'?'equity':'quant';setTrack(t);try{localStorage.setItem('onto-track',t);}catch(e){}});
'''
js=js.replace('  // 本体图谱',track_js+'\n  // 本体图谱')
nodepart=js[js.index('  var nodes=['):js.index('  var edges=[')]
nodes=[]
for m in re.finditer(r"\{id:'(.*?)',x:(\d+),y:(\d+),k:'(.*?)',props:'(.*?)',links:'(.*?)',acts:'(.*?)'\}",nodepart):
 id,x,y,k,props,links,acts=m.groups();nodes.append(dict(id=id,x=int(x),y=int(y),k=k,props=props,links=links,acts=acts))
assert len(nodes)==9
nodes.extend([
 dict(id='Factor',k='obj',props='大类、因子、描述子；定义与实现分开',links='composedOf→Descriptor；←implements FactorImplementation',acts='评审口径'),
 dict(id='FactorImplementation',k='obj',props='vendor、adjustment、usesPIT、functionVersion、pipeline',links='implements→Descriptor；vendor→DataVendor；outputTable→FactorValueTable',acts='推理、质检、计算'),
 dict(id='DataVendor',k='obj',props='统一 ID、名称；本例配置为 mock',links='←vendor FactorImplementation',acts='维护映射'),
 dict(id='Document',k='obj',props='类型、券商、分析师、原文、发布时间、knowledge_time',links='asserts→Claim；broker→Broker',acts='抽取（本例人工标注）'),
 dict(id='Claim',k='evt',props='公司、指标、期间、数值、方向、证据',links='about→Event；company→Company；←asserts Document',acts='核对冲突、确认事件')])
coords={'DataVendor':(145,480),'FactorImplementation':(145,300),'Factor':(145,120),'Document':(390,120),'Claim':(390,300),'Event':(390,480),'Analyst':(640,120),'Company':(640,300),'Security':(640,480),'Product':(875,120),'Index':(875,300),'Fund':(875,480),'Signal':(390,665),'Portfolio':(640,665)}
mappings={'Company':'FIBO PubliclyHeldCompany','Security':'FIBO ListedShare（股票示例）','Event':'自建扩展 → FIBO Occurrence；更正子类 → CorporateAction','Index':'FIBO EquityIndex','Factor':'自建扩展 → FIBO StatisticalMeasure','FactorImplementation':'自建扩展 → FIBO Formula','DataVendor':'自建扩展 → FIBO MarketDataProvider','Document':'自建金融记录 → FIBO FinancialRecord','Claim':'自建金融观点记录 → FIBO FinancialRecord'}
for n in nodes:n['x'],n['y']=coords[n['id']];n['fibo']=mappings.get(n['id'],'自建扩展；本例未摘取此类的 FIBO 映射')
js=js.replace(nodepart,'  var nodes='+json.dumps(nodes,ensure_ascii=False)+';\n')
js=js.replace("['Event','Product','mentions'],['Signal','Portfolio','→ order']","['Event','Product','mentions'],['Signal','Portfolio','→ order'],['FactorImplementation','Factor','implements'],['FactorImplementation','DataVendor','vendor'],['Document','Claim','asserts'],['Claim','Event','about'],['Claim','Company','company'],['Analyst','Document','authors']")
a=js.index('  edges.forEach(function(ed){');b=js.index('  var info=',a)
js=js[:a]+'''  var edgeLabels=[];
  var defs=el('defs',{}),marker=el('marker',{id:'arrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto-start-reverse'});
  marker.appendChild(el('path',{d:'M 0 0 L 10 5 L 0 10 z',fill:'var(--link)'}));defs.appendChild(marker);svg.appendChild(defs);
  edges.forEach(function(ed){
    var a=byId[ed[0]],b=byId[ed[1]],shape;
    if(a===b){shape=el('path',{d:'M'+(a.x+55)+','+(a.y+26)+' C'+(a.x+125)+','+(a.y+110)+' '+(a.x-125)+','+(a.y+110)+' '+(a.x-55)+','+(a.y+26),fill:'none'});}
    else{var dx=b.x-a.x,dy=b.y-a.y,t=Math.min(82/Math.max(Math.abs(dx),1),32/Math.max(Math.abs(dy),1));shape=el('line',{x1:a.x+dx*t,y1:a.y+dy*t,x2:b.x-dx*t,y2:b.y-dy*t});}
    shape.setAttribute('stroke','var(--line)');shape.setAttribute('stroke-width',1.3);shape.setAttribute('marker-end','url(#arrow)');svg.appendChild(shape);
    var label=el('text',{x:a===b?a.x:(a.x+b.x)/2,y:a===b?a.y+84:(a.y+b.y)/2-7,'text-anchor':'middle','font-size':12,fill:'var(--link)',class:'edge-label'});label.textContent=ed[2];svg.appendChild(label);edgeLabels.push({el:label,shape:shape,ids:[ed[0],ed[1]]});
  });
''' +js[b:]
js=js.replace("    gs.forEach(function(g){g.classList.toggle('sel',g.dataset.id===n.id);});","    gs.forEach(function(g){g.classList.toggle('sel',g.dataset.id===n.id);});\n    edgeLabels.forEach(function(e){var active=e.ids.indexOf(n.id)>=0;e.el.classList.toggle('active',active);e.shape.setAttribute('stroke',active?'var(--link)':'var(--line)');});")
js=js.replace("+n.acts+'</dd></dl>'","+n.acts+'</dd><dt>语义来源</dt><dd>'+n.fibo+'</dd></dl>'")
js=js.replace("g.appendChild(el('circle',{cx:n.x,cy:n.y,r:34,fill:soft[n.k],stroke:color[n.k],'stroke-width':2}));","g.appendChild(el('rect',{x:n.x-82,y:n.y-29,width:164,height:58,rx:12,fill:soft[n.k],stroke:color[n.k],'stroke-width':2}));")
js=js.replace("'font-size':12.5,'font-weight':700","'font-size':11.5,'font-weight':700")
# footer 中列主稿与增补来源，保持本地 PDF、HTML 原文件路径。
refs=heading('references',12,'参考与核实来源','真实公告查原文，技术语义查标准，教学设计与来源方法分开。')
refrows=[
('母版','reference/Palantir本体论与量化事件驱动.html','保留结构、原有七个案例、CSS、主题与图谱交互'),
('Ontology 视频整理稿','reference/Ontology本体-视频全景解读(1).html','定义、四要素、七步法与新手错误'),
('OWL 视频整理稿','reference/OWL本体语言-视频全景解读.html','逐层语言栈、Manchester 表达；识别有缺漏处用 W3C 核对'),
('CNE6，MSCI 2021.7','reference/CNLT&CNTR因子介绍 .pdf','第 2、3、13、17、18 页；Demo 不复刻其计算模型'),
('国泰君安，2015-04-26','reference/国泰君安_金融工程专题报告_基于组合权重优化的多因子选股策略.pdf','第 7–8 页去极值/标准化，第 25–26 页组合中性约束；不引用业绩'),
('FIBO 官方发布','https://github.com/edmcouncil/fibo/releases/latest','本次核对为 master_2026Q2；精确 IRI 来源见 VERSION.txt'),
('FIBO Viewer','https://spec.edmcouncil.org/fibo/ontology','相关 RDF 定义已核实；不作全库缺少某概念的断言'),
('OWL 2 Primer','https://www.w3.org/TR/owl2-primer/','开放世界、类限制、推理与普通校验的区别'),
('OWL 2 Structural Specification','https://www.w3.org/TR/owl2-syntax/','基数限制与简单对象属性的全局限制'),
('OWL 2 Profiles','https://www.w3.org/TR/owl2-profiles/','EL / QL / RL 的能力边界'),
('RDF Schema','https://www.w3.org/TR/rdf-schema/','domain / range 的类型推断语义'),
('SHACL','https://www.w3.org/TR/shacl/','显式数据的形状与完整性验证'),
('SPARQL 1.1','https://www.w3.org/TR/sparql11-query/','图查询与聚合'),
('ClickHouse ReplacingMergeTree','https://clickhouse.com/docs/reference/engines/table-engines/mergetree-family/replacingmergetree','同排序键记录在合并时替换；历史版本演示改为 MergeTree 追加保存'),
('至纯科技更正公告 2026-024','https://static.cninfo.com.cn/finalpage/2026-04-30/1225265073.PDF','第 1–2、6 页：调整范围、董事会日期、归母净利润'),
('至纯科技 2024 年报','https://www.pncs.cn/upload/file/20250429/5abd01963a7ae4a08e59185251bfd8eb.pdf','第 13 页原始利润；公司官网发布目录日期 2025-04-29'),
('至纯科技 2025 年报','https://static.cninfo.com.cn/finalpage/2026-04-30/1225267363.PDF','第 9 页对比归母与扣非归母口径'),
('康佳集团更正公告','https://static.cninfo.com.cn/finalpage/2026-04-29/1225232019.PDF','第 3、6 页：2022 / 2024 归母净利润'),
('Demo 来源明细','ontology_quant_demo/fibo/VERSION.txt','查看日期、精确来源、摘取范围与教学假设')]
refs+=table(['资料','用途'],[[f'<a href="{u}">{t}</a>',d] for t,u,d in refrows])
refs+='<p>主稿文献保留：Ball &amp; Brown (1968), JAR；Bernard &amp; Thomas (1989), JAR；Cohen &amp; Frazzini (2008), JF, “Economic Links and Predictable Returns”。它们用于交代研究脉络，不将历史论文结果当作本 Demo 的策略验证。</p>'
refs+='<div class="foot"><p>生成日期 2026-10-21。基于《Palantir 本体论与量化事件驱动》改编。所有程序输出来自本地运行；公告事实之外均为教学设定。本材料不构成投资建议。</p></div>'
body=head+what+language+fibo+layers+blocks+graph+events+buildmethod+cases+build+limits+refs+'</main></div>'+js
# 原稿显式交叉引用一并重编号（按完整短语映射，避免级联替换）。
body=re.sub(r'第 (0[1-9]) 节',lambda m:'第 '+{'01':'01','02':'04','03':'05','04':'06','05':'07','06':'08','07':'09','08':'10','09':'11'}[m[1]]+' 章',body)
# 输出必须逐字来自文件；不能对 output 区做文案替换。
from roadshow_editor import apply_revision
body=apply_revision(body)
shutil.copyfile(source,target);target.chmod(target.stat().st_mode|0o200);target.write_text(body)
print('已生成',target.name,'；贯穿同一投资—因子研究，嵌入 6 段实际运行结果与数据库明细。')
