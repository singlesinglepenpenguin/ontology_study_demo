"""HTML 的单一案例叙事：全部章节围绕 RSTR_JY / RSTR_TS。"""
import json
import re
from html import escape
from factor_components import introduction_section, component_section
from investment_graph import CSS as GRAPH_CSS, JS as GRAPH_JS

from roadshow_editor import (
    ROOT, CSS, JS, SOURCES, table, chapter, hierarchy,
    fibo_brief, fibo_reuse_figure,
    classification_figure, conflict_figure, missing_figure, relation_figure,
)


def code(text, title='展开表达方式', shown=False):
    body='<pre><code>'+escape(text)+'</code></pre>'
    if shown:return body
    return '<details><summary>'+title+'</summary>'+body+'</details>'


def result(data, key, title, shown=False):
    body='<pre data-story-output="'+key+'"><code>'+escape(data[key])+'</code></pre>'
    return body if shown else '<details><summary>'+title+'</summary>'+body+'</details>'


def introduction():
    c = '''<h2 id="what"><span class="n">01</span>本体是什么</h2>
<div class="callout takeaway"><b class="h">核心认识</b>本体把领域中的概念、关系与规则明确表示出来，使研究人员、程序和 AI 能围绕同一套含义工作。</div>
<h3>从哲学概念到计算机模型</h3>
<p>哲学里的 ontology 讨论“世界上有哪些东西、它们之间是什么关系”。其历史背景可以追溯到亚里士多德对实体与范畴的讨论。人工智能领域借用了这个词，1990 年代形成了下面常用的知识工程定义。</p>
<p>在计算机领域，我们限定一个具体任务，说明其中有哪些概念、对象、关系与规则。工程上再把这些对象接到查询、计算和受控操作，就能支持持续的业务活动；第 05 章展示这个过程。</p>
<h3>量化研究为什么需要它</h3>
<p>同叫 RSTR，不同研究员可能各自计算，也可能从不同数据商取数。数据来源、复权方式和函数版本不一致，指标结果就可能不同；只保留一个名字，使用时很难确认它的计算口径。</p>'''
    c += '<p>通过本体，将指标定义、数据来源、计算实现和版本沉淀为团队共用的标准。每次研究员或 AI 开始研究，都能找到明确的口径，引用相应实现与版本，并沿关系追溯结果。标准可以容纳多套实现，但各自的身份、差异和适用方式需要明确。</p>'
    c += table(['研究中的问题','模型要明确什么'],[
        ('两套动量结果为什么不同？','RSTR 表示指标；RSTR_JY / RSTR_TS 是两套实现，分别记录数据商、复权和函数版本'),
        ('如何复现当时的研究结果？','保留当时使用的数据快照、复权基准、计算配置与函数版本'),
        ('修改计算规范后，旧结果还能解释吗？','谁修改了哪套实现、修改依据是什么；结果关联哪只证券和哪个配置版本'),
    ])
    c += '''<p data-track-only="equity">这里的“因子”是用来刻画证券某种特征的指标；动量关注过去一段时间的价格表现。我们只用简单价格比展示本体如何组织研究，不验证选股收益。</p>
<h3>经典定义与四个关键词</h3>
<p><b>Tom Gruber（1993）</b>：本体是“对概念化的明确规范说明”；<b>Studer 等人（1998）</b>把它补充为“对共享概念化的形式化、明确的规范说明”。四个关键词分别回答一个问题：</p>'''
    c += table(['关键词','回答什么问题','同一研究中的例子'],[
        ('概念化 conceptualization','需要表示哪些重要事物和关系？','选出研究员、证券、指标、计算实现、输入版本和结果；把研究员与其研究对象、实现连接起来'),
        ('明确 explicit','约定有没有完整写出来？','实现写明复权方式、函数版本；结果写明证券、配置版本与行情版本'),
        ('形式化 formal','机器能否按明确语义处理？','用类、属性和公理表达模型；据此推类型、查关系，并用显式规则校验数据'),
        ('共享 shared','使用方是否认可同一套含义？','研究员、开发人员和 Agent 共用证券 ID、指标定义与计算配置，避免各自解释'),
    ])
    c += introduction_section(json.loads((ROOT/'outputs/factor_story.json').read_text()))
    return c


def modeling():
    c = component_section()
    c += '<h4>图中两套实现的初始配置 C1</h4>'
    c += table(['同一个指标','实现个体','数据商','复权方式','公式版本'],[
        ('RSTR','RSTR_JY','JY（模拟配置）','RatioAdj：等比','simple_momentum_v1'),
        ('RSTR','RSTR_TS','TS（模拟配置）','DiffAdj：等差','simple_momentum_v1'),
    ])
    c += '<p>两套实现共用同一组原始价格、分红与简单价格比公式。数据商名称在本例中是配置标签；第 05 章通过控制其他条件，单独观察复权方式带来的差异。</p>'
    f = fibo_brief()
    f = re.sub(r'<details>.*?</details>', '', f, flags=re.S)
    f = f.replace('例如 BrokerageFirm 表示券商类型，', '例如 MarketDataProvider 表示市场数据提供者，')
    f = f.replace('完整继承路径可点击节点查看。', '下图展开指标与计算实现的继承关系。')
    f += '<p>投资部分的 Company 继承 FIBO PubliclyHeldCompany，结果表元数据 FactorValueTable 继承 FinancialRecord。Researcher、Security、Industry、EquityIndex、PriceVersion、ResearchRun、FactorObservation 等是本地自建类型，本例没有把它们标为 FIBO 直接提供的类。</p>'
    reuse = fibo_reuse_figure().replace('class="v-node rule"','class="v-node fact"').replace('class="v-node inferred"','class="v-node rule"')
    c += f + reuse
    c += '<p><b>RSTR 可以直接作为 FactorDefinition 的个体吗？</b>可以，写成 <code>RSTR a FactorDefinition</code> 就能表示“RSTR 是一个指标定义”。如果只需要统一名称、查找实现，不必增加中间层。</p>'
    c += '<p>本例增加 PriceDescriptor，是为了让后面的规则识别“实现了价格指标的计算实现”，自动归入 PriceImpl。Descriptor 只是再加的一层基础指标分组，并非这条推理的必要条件；PriceDescriptor 也可以直接继承 FactorDefinition。应按查询与规则的需要决定层次，层数多不代表模型更好。</p>'
    c += '<h4>图谱中还可以复用哪些 FIBO 概念</h4><p>FIBO 可复用的概念不限于前面三个。下表列出与这张投资图谱相关的候选；具体采用时仍要核对定义，不表示当前 Demo 已全部接入。</p>'
    c += table(['名称','英文名','怎么用更合适'],[
        ('公众持股公司','PubliclyHeldCompany','承接上市公司的基本含义，补充本地公司标识与市场属性'),
        ('证券、普通股、上市股票','Security / CommonShare / ListedShare','按对象性质选择证券或股票类型，再扩展 A 股相关属性'),
        ('股票指数','EquityIndex','表示股票指数，再连接成分证券及基准关系'),
        ('集合投资载体、汇集基金','CollectiveInvestmentVehicle / PooledFund','按基金的实际结构选用；基金与基金份额分别建模'),
        ('交易所交易基金','ExchangeTradedFund','明确是 ETF 时采用，不把所有指数基金都当作 ETF'),
        ('投资组合','Portfolio','表示为管理目标组织的一组持有项，再连接持仓、基准与信号'),
        ('产品','Product','表示公司生产或销售的具体产品，供事件提及和公司关系使用'),
        ('行业分类项、行业分类体系','IndustrySectorClassifier / IndustrySectorClassificationScheme','复用分类结构，再补充所用行业体系、分类项与版本'),
        ('事件','Occurrence','作为一般事件基础，再定义产品公告、分红等具体事件类型'),
        ('现金分红行动','CashDividendAction','承接现金分红事件；所在模块标记为 Provisional，选用时注明成熟度'),
        ('计算过程','Calculation','描述一次实际计算，补充发起研究员、输入版本和运行结果'),
        ('官方收盘价、价格分析度量','OfficialClosingPrice / PriceAnalytic','分别承接价格与价格分析语义，修订版本和本地计算配置另行扩展'),
    ])
    c += '''<h3>本体构建的七步迭代</h3>
<p>七步都围绕X研究员对 StockA 的这项动量研究。每格第一行是这一步用什么做。</p>
<ol class="build-flow">
<li><div class="stepcard"><p class="use">用：要回答的问题</p><b><span class="no">1</span>定问题</b><p>研究谁、用哪套实现；为什么结果不同；配置是否完整；当时用哪个版本；修订后能否复现旧结果。</p></div></li>
<li><div class="stepcard"><p class="use">用：FIBO 里已有的类</p><b><span class="no">2</span>复用</b><p>指标定义接 StatisticalMeasure，计算实现接 Formula，数据商接 MarketDataProvider。</p></div></li>
<li><div class="stepcard"><p class="use">用：同一张名称表</p><b><span class="no">3</span>统一叫法</b><p>RSTR 是指标。RSTR_JY、RSTR_TS 是两套实现。RatioAdj、DiffAdj 是复权取值。</p></div></li>
<li><div class="stepcard"><p class="use">用：子类</p><b><span class="no">4</span>搭层次</b><p>价格指标 → 基础指标 → 指标定义。RSTR 属于价格指标。</p></div></li>
<li><div class="stepcard"><p class="use">用：OWL 与 SHACL</p><b><span class="no">5</span>写规则</b><p>implements 连接实现和指标。PriceImpl 用等价定义。复权必须填写。</p></div></li>
<li><div class="stepcard"><p class="use">用：Turtle 事实</p><b><span class="no">6</span>填数据</b><p>录入 X研究员、StockA、两套实现及价格版本。计算生成结果对象；缺项、冲突只改副本。</p></div></li>
<li><div class="stepcard"><p class="use">用：HermiT、SHACL、Python</p><b><span class="no">7</span>核对</b><p>核对图查询、分类、缺项、复权差异与历史复现。对不上就回到前面某一步。</p></div></li>
</ol>
<p class="model-note">箭头是顺序。第 03—06 章展示这套模型的验证、计算与配置修订。</p>'''
    return chapter('graph',2,'如何构建本体','将投资对象与因子模型连接起来，再明确问题、复用术语、定义关系与规则。',c)


def language(data):
    c = '''<h3>语义技术栈的分工</h3>
<p>沿用图中的计算实现 <b>RSTR_JY</b> 和指标 <b>RSTR</b>，依次介绍身份标识、事实表示、类型词汇、逻辑公理、数据校验与查询。</p>
<div class="fig"><div class="flow"><span><b>IRI</b><br>给 RSTR_JY 一个固定地址</span><span><b>RDF</b><br>记下“它实现 RSTR”</span><span><b>RDFS</b><br>推出它是计算实现</span><span><b>OWL</b><br>再推出它是价格类实现</span><span><b>SHACL</b><br>检查复权有没有填</span><span><b>SPARQL</b><br>把两套配置查出来</span></div><div class="cap">这是讲解顺序。SHACL 与 SPARQL 可直接处理 RDF，不要求先使用 OWL；3.5、3.6 分别展开校验与查询。</div></div>
<h4>RDF、OWL 和 Turtle 不是互斥选项</h4>
<p><b>RDF</b> 是用三元组组织信息的图数据模型；<b>OWL</b> 是定义类、属性和逻辑公理的本体语言，其内容可以表达为 RDF 图；<b>Turtle</b> 是保存 RDF 图的文本格式，常用扩展名为 .ttl。本例用 OWL 构建本体，以 Turtle 保存定义与事实。用 RDFLib 读取这些内容，并不意味着只用了 RDF、没有使用 OWL。</p>
<h3>RDF 与 RDFS：事实和类型</h3>
<p><b>IRI</b> 是对象的地址，不是显示名称。页面上写 RSTR_JY，机器认的是整段地址。显示名可以改，地址不变，就还是同一个对象。</p>'''
    c += code('https://example.org/quant#RSTR_JY', shown=True)
    c += '<p><b>RDF</b> 把一条事实写成三截：谁、什么关系、指向谁。下面是 Turtle，一种把这些三截写进文本的格式。<code>q:</code> 是上面那个地址的缩写。<code>a</code> 表示“类型是”。</p>'
    c += code('''@prefix q: <https://example.org/quant#> .
q:RSTR a q:PriceDescriptor .
q:RSTR_JY q:implements q:RSTR ;
    q:vendor q:JY ;
    q:adjustment q:RatioAdj ;
    q:functionVersion "simple_momentum_v1" .''', shown=True)
    c += '''<p>逐行就是：</p>
<ul>
<li>RSTR 的类型已经写明，是价格指标 PriceDescriptor。</li>
<li>RSTR_JY 实现 RSTR，数据商是 JY，复权是 RatioAdj，公式版本是 simple_momentum_v1。</li>
<li>这几行没有写 RSTR_JY 属于哪个类。RDF 只负责记下事实，不会补类型。</li>
</ul>
<p><b>RDFS</b> 给这些关系加一层词汇：这个关系的主语应该是哪一类。本例写的是：谁有 implements，谁就是计算实现。</p>'''
    c += code('''q:implements rdfs:domain q:FactorImplementation ;
             rdfs:range q:FactorDefinition .''', shown=True)
    c += '''<p>于是机器可以补上一句：RSTR_JY 是 FactorImplementation，也就是计算实现。到这里停住。RDFS 还不知道“价格类实现”是什么，所以不会写出 PriceImpl。定义域只用于推断，不会因为填错就把这条数据拒掉。</p>
<h3>OWL：逻辑定义与自动分类</h3>
<p><b>OWL</b>（Web Ontology Language，本体语言）可以用逻辑公理定义类与关系。这一节先看图中计算实现的自动分类：RSTR_JY 没写类型，推理程序 HermiT 根据定义把 PriceImpl 补上。</p>
<p>上一层已经能说它是计算实现。价格类实现还要多一个条件：它实现的那个指标得是价格指标。OWL 把这两条写成充分必要条件：</p>'''
    c += code('''Class: PriceImpl
  EquivalentTo: FactorImplementation
    and (implements some PriceDescriptor)''', shown=True)
    c += '''<ul>
<li><b>PriceImpl</b>：要定义的类，中文是价格类实现。</li>
<li><b>EquivalentTo</b>：左右两边是一回事。满足右边的，就是 PriceImpl；已经标成 PriceImpl 的，也必须满足右边。如果只写“PriceImpl 是一种计算实现”，机器不能反过来说“凡是实现了价格指标的都是 PriceImpl”。</li>
<li><b>FactorImplementation</b>：先得是计算实现。这一半来自上一节的定义域。</li>
<li><b>and</b>：两个条件都要成立。</li>
<li><b>implements some PriceDescriptor</b>：implements 至少指向一个价格指标。RSTR 的类型是 PriceDescriptor，所以这一半成立。</li>
</ul>
<p>两半都成立，HermiT 就给 RSTR_JY 补上 PriceImpl。RSTR_TS 同样实现 RSTR，所以也补上。数据里没有手写这两个类型。本次运行结果是：</p>'''
    c += result(data,'reasoning','实际分类结果',shown=True)
    c += '<p>some 表示“至少有一个”，不表示数据文件里已经写了 PriceImpl 这几个字。only、value、exactly 这几个限制本例的自动分类没有用到；exactly 留到 3.5，用来说明“逻辑上应该有一个复权值”和“数据里有没有写下”不是同一件事。</p>'
    c += classification_figure()
    c += '<h3>常见逻辑公理</h3>' + table(['公理','沿用同一示例的解释'],[
        ('类互斥','FactorDefinition 与 FactorImplementation 互斥：指标定义和计算实现按本例约定是不同角色'),
        ('个体不同','RatioAdj 与 DiffAdj 显式声明不同；仅仅名称不同不足以证明是不同对象'),
        ('函数属性','adjustment 最多对应一个值；不表示必须显式填写'),
        ('传递属性','Momentum 由 MomentumFactor 组成，后者由 RSTR 组成，因此可推出 Momentum composedOf RSTR'),
        ('逆属性','MomentumFactor composedOf RSTR，可反向推出 RSTR partOf MomentumFactor'),
        ('属性链','RSTR_JY implements RSTR，再沿 partOf，可推出它 contributesTo MomentumFactor'),
    ])
    c += '<p>为了记录 RSTR 在动量体系中的位置，这里把 Momentum（动量大类）和 MomentumFactor（动量风格因子）也记为个体。它们描述 RSTR 的业务归属层次；名称中的“大类”不表示它本身就是 OWL 类。</p>'
    rel = relation_figure().replace('Value','Momentum').replace('BookToPrice','MomentumFactor').replace('BTOP','RSTR').replace('class="v-node fact"','class="v-node rule"')
    c += rel
    c += '<h3>OWL 与 SHACL：一致性和完整性</h3><p>先复制 RSTR_TS 的配置，再给它加上第二个复权值。这改变的是同一个实现的测试副本。</p>'
    c += conflict_figure().replace('错误样本在 conflict.ttl 中注入。','错误值只在测试副本中注入。')
    c += '<p>再复制 RSTR_JY 的配置，删除 adjustment。此时 OWL 可以允许一个尚未知名的值，因而仍然一致；SHACL 则检查当前事实中有没有显式取值。</p>'
    missing = missing_figure().replace('RSTR_LEGACY','RSTR_JY')
    missing = missing.replace('BTOP_TEAM_X 的 PIT 缺项同理；完整报告有两条违规。','这里检查的是 RSTR_JY 的缺项副本；正常配置保留完整。')
    c += missing + result(data,'validation','展开本次实际运行：正常、缺项与冲突三种状态')
    c += '<h3>SPARQL 查询与推理范围</h3><p>SPARQL 可以按 implements 找到两套实现，取出 vendor 和 adjustment。它查询已记录或已推导的事实；具体价格计算交给程序。</p>'
    c += code('''SELECT ?impl ?vendor ?adjustment WHERE {
  ?impl q:implements q:RSTR ;
        q:vendor ?vendor ;
        q:adjustment ?adjustment .
}''','展开配置查询的结构（q: 前缀同上）')
    c += table(['范围','适用方向','本例怎样使用'],[
        ('OWL 2 DL','在规定限制下支持较丰富的逻辑表达','使用 HermiT 做分类与一致性检查'),
        ('OWL 2 RL','适合基于规则推导事实','SHACL 前先推导所需类型'),
        ('OWL 2 EL / QL','分别侧重大类层次推理、数据库查询改写','作为选型背景；本例不声称整体符合这两个子语言'),
    ])
    c += '<p class="model-note">推理依赖事实与公理，不能证明行情真实。不同语言与推理机的表达能力有边界；例如传递属性不能随意用于 OWL 2 DL 的基数限制。</p>'
    c += '<p>模型能够正确表达与推理之后，还要检查这些事实在研究时点是否已经可知。下一章把对象、属性和关系放回时间轴，说明量化回测为什么需要这层约束。</p>'
    return chapter('language',3,'本体语言：表达、推理与校验','从图中的计算实现与指标出发，逐步表达事实、推出类型、校验配置。',c)


def time_chapter(data):
    c = '''<h3>从语义正确到历史可用</h3>
<p>前面三章说明了本体是什么、怎样构建，以及如何表达、推理与校验。现在把这些能力放到量化研究里：<b>一个对象即使类型正确、字段完整，也可能在历史决策时点尚不可知。</b></p>
<p>晚间公告用于当天收盘决策、后来修订的利润用于更早的信号、今天的成分股名单用于过去的股票池，都会把未来信息带回历史。这种前视偏差会让回测收益失真。未来价格、事后版本、后来的关系和模型记忆，都可能成为泄露来源。</p>
<p>本体在这里的作用，是统一“什么信息、哪种关系、何时有效、何时可知”的含义，再由查询与计算程序执行这些限制。这样，同一套研究口径才能用于历史复现，而不仅是得到一个解释得通的结果。</p>
<h3>事件的三个时间与两条时间轴</h3>
<p>沿用图中的产品更新事件 ProductUpdate，区分三个问题：产品什么时候上线，公告什么时候公开，研究系统什么时候收到并能使用。它们不能只压成一个“日期”。</p>'''
    c += table(['时间字段','回答什么问题','同一事件的时间示意'],[
        ('valid_time / valid_from、valid_to','现实中的事件何时发生，或某种关系在哪段时间有效？','假设产品在交易日 T 的上午上线'),
        ('announce_time / disclosed_at','来源何时公开发布这条信息？','假设公司在 T 日 20:00 发布产品更新公告'),
        ('knowledge_time','研究系统何时真正获得这版信息并可用于研究？','假设系统在 T 日 20:03 才收到并完成必要处理'),
    ])
    c += '''<p>这体现了<b>双时间（bitemporal）</b>建模的核心：分别保存业务有效时间，以及系统对信息的记录历史。量化研究还需要明确业务上的可知时间；数据库今天补录一条旧公告，不能直接把今天的入库时间当作它当年已被系统获取的证据，也不能反过来仅凭公告日期假定当年已知。</p>
<div class="callout"><b class="h">历史决策的基本条件</b><p>使用的每个数据或关系版本，都必须满足 <code>knowledge_time ≤ 决策时刻</code>；若同一记录有多版，要从当时已知版本中选择适用版本。关系是否成立，还要检查它在目标时点是否处于有效区间。</p></div>
<div class="fig"><div class="flow"><span>T 日 14:55 决策<br>尚不知道晚间公告</span><span>T 日 20:00<br>公告公开</span><span>T 日 20:03<br>系统实际可用</span><span>下一可交易时点<br>按策略与成交条件执行</span></div><div class="cap">时间为说明原理的假设。本例若采用“日盘竞价、下一交易日开盘执行”的策略设定，还需按交易日历、处理延迟、停牌及实际成交条件判断；不能回到 T 日收盘成交。</div></div>
<h3>事件量化中常见的时间错误</h3>'''
    c += table(['场景','典型错误','本体与查询中的处理'],[
        ('盘后 / 周末公告','仅按公告日期，把收盘后才公开的信息用于当天收盘交易','保存精确发布时间、可知时间与时区；映射到策略允许的下一可交易时点。日频“次日开盘”是执行假设，还要检查休市、停牌与成交条件'),
        ('财报修订','用后来修订的盈利和事后预期数据，生成更早时点的盈利超预期信号（SUE）','保留盈利及预期数据的来源和版本，按决策时点取当时可知的口径；修订版不覆盖原版'),
        ('供应链关系','把后来披露的客户名单用于更早年份的关系传导回测','关系本身记录 valid_from / valid_to、disclosed_at、knowledge_time 及来源；报告期、公开时间与系统可知时间分开保存'),
        ('指数成分','用当前成分股集合回测历史，漏掉已经调出或退市的证券','成分关系保留生效与剔除区间、公告及可知时间；股票池按历史时点恢复，避免幸存者偏差'),
        ('LLM 抽取','今天的模型重读旧公告，输出掺入训练时已见过的后续事件或股价信息','记录 extractor_version、model_version、训练数据截止信息、prompt_version、抽取时间及原文来源；采用时间匹配的数据和模型评估，并限制检索工具的信息范围'),
    ])
    c += '''<details><summary>为什么记录模型版本还不够</summary>
<p>若要复盘当年的实际系统，应使用当时归档的输入、模型和抽取结果。若是在研究新算法的历史效果，不要求模型当年已部署，但必须明确训练信息的时间边界，并做时间外或前瞻验证。</p>
<p>把提示词写成“你只知道当年的信息”，或仅保存 extractor_version，都不能证明模型没有记住后来的结果。今天生成的抽取结果也不能直接改写成当年就已生成的信号；需要区分历史实盘复盘与新算法回测。</p></details>
<h3>关系也需要时间与版本</h3>
<p>公司、证券留了历史快照，关系若始终指向“当前状态”，仍然会漏入未来信息。供应链、股东持仓、研究覆盖和指数成分，都应把关系当作有来源、有有效期、也有可知历史的记录。</p>
<p>以图中的 <code>StockA — memberOf → BroadIndex</code> 为例：提前公布下周生效的调入公告，可以在公告可知后用于研究调入事件；但生效日前，不能把 StockA 当作已经属于该指数的成分股。</p>'''
    c += table(['关系记录需要什么','用途'],[
        ('两端对象 ID、关系类型与来源','明确谁与谁有什么关系，依据是什么'),
        ('valid_from / valid_to','描述这条关系在现实中何时有效；约定边界，如开始含、结束不含'),
        ('disclosed_at、knowledge_time','区分何时公开与系统何时实际可用，阻止事后关系进入早期决策'),
        ('版本与更正历史','关系被修订时保留旧版；不确定的生效日期保留不确定性，不凭报告年份补出精确日期'),
    ])
    c += '''<div class="fig"><div class="flow"><span>选定决策时刻</span><span>恢复当时可知的关系版本</span><span>检查目标时点的有效区间</span><span>再遍历、计算或生成信号</span></div><div class="cap">先恢复当时已知的版本，再判断有效性；避免新版更正后，又因过滤顺序不当把旧版关系重新选出来。</div></div>
<h3>回到同一示例：按时点选择输入</h3>
<p>后面的运行演示将这个原则落实到 StockA 的价格与计算配置。价格 V1 的窗口末价为 117.926854，后来收到的模拟修订 V2 为 119。它用于演示“版本怎样影响研究”，并非某只真实股票发生过的行情更正，也不表示历史成交价每天都会变化。</p>'''
    c += table(['同一条价格记录','V1：首次收到','V2：模拟修订'],[
        ('窗口末价','117.926854','119.000000'),
        ('系统可知时间','2025-06-03 16:00:00','2025-06-04 10:00:00'),
        ('2025-06-03 17:00 的查询','可以使用','当时尚不可知'),
        ('2025-06-04 11:00 的查询','历史版本保留','采用已收到的修订版'),
    ])
    c += result(data,'versions','查看本例实际按时点查询与重算结果')
    c += '<p>计算规范也保留 C1 / C2，结果同时记录证券、实现、配置版本和行情版本。第 05 章把模型与数据连成完整构建示例，第 06 章展示真实 AI 对话如何查询这些依据并调用计算。</p>'
    c += '<p class="model-note">本地 Demo 已运行价格与配置的时点选择及历史复现；本章其他场景用于说明时间建模要求，尚未实现完整的事件成交仿真与动态关系时点服务。OWL 定义含义与规则，版本筛选和交易约束仍由程序执行。</p>'
    return chapter('time',4,'量化研究中的时间与前视偏差','统一口径之后，还要保证每次历史决策只使用当时可知的信息。',c)


from batch_story import demo_chapter, implementation


def update_sources():
    p=ROOT.parent/'sources.md'
    old=p.read_text()
    block='''<!-- roadshow-sources:start -->
## 路演 HTML：单一动量示例的资料与边界

当前 HTML 的 1.4 以可点击图谱连接研究员、公司、证券、独立的行业与指数、基金、产品、事件、因子定义与实现、价格版本、结果、信号、组合和订单草稿；2.1 按母版 blocks 的构件顺序逐项对应。计算实现始终是 FactorImplementation 类；删除了 1.4 的可选因子层次说明。Event 节点补充 about / mentions；同一示例公司产品更新公告连接 ExampleCo / ProductA，现金分红仅关联公司与证券，不强行为分红填入产品关系。

当前 `ontology-quant-roadshow.html` 全文围绕 X研究员研究 StockA 并维护 RSTR_JY / RSTR_TS 的一项研究：概念定义 → 投资与因子图谱 → 七步建模 → 推理校验 → 同一价格修订 → 两种复权计算 → 配置修订与历史复现。所有新投资对象和关系为模拟；没有引入真实股票成分或行业归属断言。

- 哲学与计算机定义：SEP、Gruber、Studer；语言语义：W3C RDF/RDFS/OWL/SHACL。正文不展示引用。1990 年代指经典知识工程定义的发表年代，不断言人工智能到那时才首次使用 ontology。四要素是本文的解释框架，不声称所有本体都只能用四种构件；数据库校验也不等同于 OWL 公理语义。
- FIBO 的全称、用途与维护方式依据官方介绍。FactorDefinition / FactorImplementation / DataVendor 等是本例自建类，分别继承 StatisticalMeasure / Formula / MarketDataProvider。完整取词记录仍在 `ontology_quant_demo/fibo/VERSION.txt`。
- 新增“图谱中还可以复用哪些 FIBO 概念”三列表，候选来自官方 2026Q2 RDF 源码。表格区分可复用候选与当前代码已连接的类；CashDividendAction 所属 SecurityRelatedCorporateActions 模块为 Provisional。RSTR 可直接作为 FactorDefinition 个体，PriceDescriptor 是本例演示 PriceImpl 自动分类的选择，Descriptor 中间层并非必要。
- 七步迭代对应用户提供的 Ontology 视频稿 11:39；本页能力问题全部围绕同一个因子场景。
- Descriptor 在这里指 Barra 模型中的基础指标，不是所有量化研究的统一术语。CNE6 第 13 页用于 RSTR 的背景含义；本例数值公式为简单价格比，按用户要求不复刻 CNE6。
- 两种复权计算沿用同一 `prices.csv`。价格 V2=119、两个可知时间为同一记录的模拟修订；原始数据不改动，价格、配置、结果与操作日志保存在独立的本地 ClickHouse 库中。
- `factor_story_run.py` 使用因子事实的限定子集及 `research_ext.ttl` / `research_context.ttl`，运行分类、正常 / 缺项 / 冲突验证、图查询、计算与版本选择。`research_workflow.py` 保留原 StockA 单窗口的配置修订与历史复现。`batch_research.py` 从 `data/batch_catalog.ttl` 解析共享实现配置、数据表引用和工具，实际计算 240 只模拟股票 × 60 个月 × 两套 C1，共 28,800 条因子值；批量数值保存在独立 ClickHouse 表中，不生成逐值图节点。第 05 章合并原介绍和截图为“图谱构建示例”，第 06 章为真实“AI 对话示例”，由 `batch_story.py` 编排，所有截图内嵌。
- 本次批量输入完整快照 M1 包括 2019-06—2025-05 的 72 个月模拟日历月末价格及分红，前 12 个月用于预热，输出 2020-06—2025-05 的 60 个月。StockA 最后 13 点直接沿用原 `prices.csv`，并赋予 2024-05-31—2025-05-31 的模拟日期，不宣称真实行情或真实交易日。M1 不同于原示例仅末价的 V1 / V2；教学入口每次重建同一快照，不是生产环境的不可变存储系统。
- `outputs/agent_payload.json` 为离线汇总工具返回，仅含研究参数、两行汇总、比较统计及五条差异样本。`inspect_stock_window` 按证券和观测日期查询 13 点输入、分红、配置与因子值，并重算核对。
- `chat_app.py` / `chat_tools.py` / `chat_ui/` 提供独立的真实 DeepSeek 对话、流式公开回答、业务工具步骤、cookie 隔离的本机对话历史、本体目录和只读数据核验；未复制采购项目的账号、审批或业务数据。四组实际模型问答与工具返回保存于 `outputs/ai_dialogues.json`；新第 06 章读取这些实录及浏览器截图，不伪造模型回答。
- 对话计算前必须在本轮查询定义、研究范围及完整输入区间事件；模型实际调用这些工具后，程序重算 28,800 个值并逐值核对，一致时复用原结果表，避免重复写入。现金分红检查仅决定按登记规则处理复权，不执行未经验证的异常因果归因。
- 第 05 章保留函数级角色规则、配置修订与日志；对话工具只读查询及计算，不支持修改配置。未实现登录认证、多人审批、自动调度、行级权限或 Palantir 平台服务。`ontology/research_ext.ttl` 中 Researcher、Security、Industry、EquityIndex、PriceVersion、ResearchRun、FactorObservation 等均是本地自建类，不冒称直接复用 FIBO。
- 早期财报、消息、事件和独立截面示例不再展示于这份 HTML；其他本地 Demo 文件保留，不作为当前文章的并列案例。

- 新增的 Fund、Product、Signal、Portfolio、Order 为自建类型。SignalA 使用同一 RES-1 与示例阈值规则生成，指向 StockA 与 PortfolioA；OrderDraft 仅为研究草稿，不发送交易指令。图谱的 Researcher 承接母版 Analyst 的研究角色。

### 时间口径与前视偏差

第 04 章承接语义模型与技术栈，转向量化研究的历史信息边界：有效时间、公开发布时间、系统可知时间分别定义；双时间区分业务有效与系统记录历史，knowledge_time 以研究系统实际可用为业务约定，不直接等同于来源时间或今天补录时间。

- [上交所交易机制与成交约束](https://english.sse.com.cn/start/trading/mechanism/)及[交易规则（2026 年修订）](https://www.sse.com.cn/lawandrules/sselawsrules2025/fund/trading/c/c_20260424_10817739.shtml)：不同交易机制与成交条件不同，正文不将 15:00 后信息一律保证为次日开盘成交；日盘竞价、下一交易日开盘仅为示例策略假设。
- [IBM：双时间查询](https://www.ibm.com/docs/en/ias?topic=bt-querying)：BUSINESS_TIME 与 SYSTEM_TIME 分开查询。
- [Scaling Point-in-Time Language Models，NBER 35247](https://www.nber.org/papers/w35247)：按信息时间构建模型检查点，讨论历史研究中的模型训练信息泄露；不把仅记录模型版本或提示时间限制视为消除泄露。
- 盘后公告、财报修订、供应链、历史指数成分及 LLM 抽取为时间风险清单；不意味着当前 Demo 已实现这些完整业务。单窗口演示价格 / 配置版本选择及历史复现；批量研究按运行时可知的固定 M1 重算历史月份，不声称逐月重放当时信息集，不构成策略回测。
- 事件三时间示例和关系有效区间为本稿建模设计。交易日 T、20:00 公告和 20:03 系统可用均为假设；不引用真实公司的历史披露记录。

### 操作化构件的依据与适配

构件表结构参照用户指定的本地母版 `reference/Palantir本体论与量化事件驱动.html#blocks`。Object Type、Property、Shared Property、Interface、Link Type、Object Set、Function、Action Type、Writeback、自动触发、Agent、权限与对象客户端均使用同一 RSTR 场景解释。OWL 类与 Palantir 对象类型不是相同技术机制；未实现的产品能力明确标成应用设计。

- [Palantir Ontology 概览](https://www.palantir.com/docs/foundry/ontology/overview)：语义与操作化构件、Interface 的位置。
- [Action 权限](https://www.palantir.com/docs/foundry/action-types/permissions)：操作权限与提交条件的控制。
- [对象编辑](https://www.palantir.com/docs/foundry/object-edits/overview)：来源数据与应用编辑组合。
- [编辑物化](https://www.palantir.com/docs/foundry/object-edits/materializations)：OSv1 / OSv2 的回写与物化不同，正文不再断言所有版本都使用独立回写表。
- [Ontology SDK](https://www.palantir.com/docs/foundry/ontology-sdk/overview)：面向对象查询与操作的客户端。

- [ClickHouse 官方 chDB Python 文档](https://github.com/ClickHouse/clickhouse-docs/blob/main/docs/chdb/install/python.md)：在 Python 进程内执行 ClickHouse，支持本地持久化会话；当前 Demo 实际使用 Session。
- [DeepSeek 官方工具调用指南](https://api-docs.deepseek.com/guides/tool_calls/)：模型选择外部工具，应用执行后将结果返回模型；本例使用非思考模式，不把 reasoning_content 当作界面步骤。
- [DeepSeek Chat Completions API](https://api-docs.deepseek.com/api/create-chat-completion/)：流式公开回答、工具调用参数与工具结果消息。
- [Studer 等论文的 KIT 作者机构书目](https://publikationen.bibliothek.kit.edu/302598)：核对作者、1998 年与期刊卷页；正文措辞对应下方 DOI 所列原论文。

### 依据索引

'''
    for module in ['BE/LegalEntities/CorporateBodies', 'FBC/FinancialInstruments/FinancialInstruments',
                   'SEC/Equities/EquityInstruments', 'IND/MarketIndices/BasketIndices',
                   'SEC/Securities/Pools', 'SEC/Funds/Funds', 'FND/OwnershipAndControl/Ownership',
                   'FND/ProductsAndServices/ProductsAndServices', 'FND/Arrangements/ClassificationSchemes',
                   'FND/DatesAndTimes/Occurrences', 'CAE/CorporateEvents/SecurityRelatedCorporateActions',
                   'FBC/FinancialInstruments/InstrumentPricing']:
        block+=f'- [FIBO 官方源码：{module}](https://github.com/edmcouncil/fibo/blob/master_2026Q2/{module}.rdf)\n'
    for label,url in SOURCES.values():
        if any(x in label for x in ['Brown','Thomas','Frazzini','至纯','国泰']):
            continue
        block+=f'- [{label}]({url})\n'
    block+='\n<!-- roadshow-sources:end -->'
    p.write_text(re.sub(r'<!-- roadshow-sources:start -->.*?<!-- roadshow-sources:end -->',lambda m:block,old,flags=re.S))


def build_story(raw):
    data=json.loads((ROOT/'outputs/factor_story.json').read_text())
    head=raw.split('<h2 id="',1)[0]
    head=re.sub(r'<p class="lede">.*?</p>','<p class="lede">从本体的概念、构建与技术语言出发，讨论它如何统一量化研究口径、约束历史信息范围，并以同一项研究展示实际效果。</p>',head,flags=re.S)
    head=re.sub(r'<div class="callout"><b class="h">教学数据说明</b>.*?</div>',
                '<div class="callout"><b class="h">示例数据说明</b>全文围绕X研究员研究示例 A 股 StockA 的同一项动量研究。公司、证券、行业、指数关系、数据商配置及价格均为模拟；本地代码实际执行查询、校验、计算和配置修订，不代表策略业绩。</div>',head,flags=re.S)
    head=re.sub(r'<p data-track-only="[^"]+">阅读路径：.*?</p>','',head,flags=re.S)
    head=re.sub(r'<p class="source-note">.*?</p>','',head,flags=re.S)
    head=head.replace('把口径写成规则，<br>让事件研究','把口径写成规则，<br>让量化研究')
    head=re.sub(r'<title>.*?</title>','<title>本体论与量化研究</title>',head)
    head=re.sub(r'<h1>.*?</h1>','<h1>本体论与<em>量化研究</em></h1>',head,flags=re.S)
    tail=raw[raw.index('</main>'):]
    tail=re.sub(r'  // 图 5：示意 CAR.*?(?=\}\)\(\);)', '', tail, flags=re.S)
    body=head+introduction()+modeling()+language(data)+time_chapter(data)+demo_chapter(data)+implementation(data)
    body+='<div class="foot"><p>同一示例贯穿全文。模拟数据用于解释建模与计算，不构成投资建议。</p></div>'+tail
    body=re.sub(r"  // 本体图谱.*?(?=\}\)\(\);)", "", body, flags=re.S)
    body=hierarchy(body)
    body=body.replace('</style>',CSS+GRAPH_CSS+'</style>',1).replace('</body>',JS+GRAPH_JS+'</body>',1)
    update_sources()
    return body
