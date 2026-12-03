"""路演稿的阅读结构、OWL 图解和引用；构建时嵌入为单文件。"""
from pathlib import Path
from html import escape
import re

ROOT = Path(__file__).resolve().parent
SOURCES = {
    'philosophy': ('哲学中的 ontology', 'https://plato.stanford.edu/entries/logic-ontology/'),
    'gruber': ('Gruber，1993 原文', 'https://tomgruber.org/writing/ontolingua-kaj-1993.pdf'),
    'studer': ('Studer 等，1998 原文', 'https://doi.org/10.1016/S0169-023X(97)00056-6'),
    'owl': ('W3C OWL 2 入门', 'https://www.w3.org/TR/owl2-primer/'),
    'syntax': ('W3C OWL 2 结构规范', 'https://www.w3.org/TR/owl2-syntax/'),
    'profiles': ('W3C OWL 2 子语言', 'https://www.w3.org/TR/owl2-profiles/'),
    'rdfs': ('W3C RDF Schema', 'https://www.w3.org/TR/rdf-schema/'),
    'shacl': ('W3C SHACL', 'https://www.w3.org/TR/shacl/'),
    'palantir': ('Palantir 官方 Ontology 说明', 'https://www.palantir.com/docs/foundry/ontology/overview'),
    'google': ('Google，2012 原始公告', 'https://search.googleblog.com/2012/05/introducing-knowledge-graph-things-not.html'),
    'dbpedia': ('DBpedia 官方本体说明', 'https://www.dbpedia.org/resources/ontology/'),
    'fibo': ('FIBO 2026Q2 官方发布', 'https://github.com/edmcouncil/fibo/releases/tag/master_2026Q2'),
    'fibo_intro': ('FIBO 官方介绍：定义、用途与维护组织', 'https://edmcouncil.org/frameworks/industry-models/fibo/'),
    'ball': ('Ball & Brown，1968', 'https://www.jstor.org/stable/2490232'),
    'bernard': ('Bernard & Thomas，1989', 'https://doi.org/10.2307/2491062'),
    'cohen': ('Cohen & Frazzini，2008', 'https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.2008.01379.x'),
    'correction': ('至纯科技更正公告，第 6 页', 'https://static.cninfo.com.cn/finalpage/2026-04-30/1225265073.PDF#page=6'),
    'annual': ('至纯科技原年报，第 13 页', 'https://www.pncs.cn/upload/file/20250429/5abd01963a7ae4a08e59185251bfd8eb.pdf#page=13'),
    'cne6': ('CNE6 本地资料，第 3、13、18 页', 'reference/CNLT&CNTR因子介绍 .pdf'),
    'gtja': ('国泰君安本地报告，第 7–8、25–26 页', 'reference/国泰君安_金融工程专题报告_基于组合权重优化的多因子选股策略.pdf'),
}

def cite(*keys, note='依据'):
    # 引用由 persist_sources 集中保存；阅读页只保留正文与示例边界。
    return ''

def table(headers, rows):
    return '<div class="tbl"><table><thead><tr>'+''.join('<th>'+h+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+c+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'

def output(name, title):
    return '<details><summary>'+title+'</summary><pre class="demo-output" data-output="'+name+'"><code>'+escape((ROOT/'outputs'/name).read_text())+'</code></pre></details>'

def node(x, y, w, title, lines=(), kind='fact', step=None):
    attrs=f' data-reveal="{step}"' if step is not None else ''
    text=f'<text x="{x+w/2}" y="{y+27}" text-anchor="middle" class="v-title">{escape(title)}</text>'
    for i,line in enumerate(lines):text+=f'<text x="{x+w/2}" y="{y+51+i*21}" text-anchor="middle" class="v-note">{escape(line)}</text>'
    height=66+21*max(0,len(lines)-1)
    return f'<g class="v-node {kind}"{attrs}><rect x="{x}" y="{y}" width="{w}" height="{height}" rx="12"/>{text}</g>'

def edge(x1,y1,x2,y2,label='',kind='fact',step=None):
    attr=f' data-reveal="{step}"' if step is not None else ''
    return f'<g class="v-edge {kind}"{attr}><path d="M{x1},{y1} L{x2},{y2}"/><text x="{(x1+x2)/2}" y="{(y1+y2)/2-9}" text-anchor="middle" class="v-note">{escape(label)}</text></g>'

def figure(id,title,svg,caption,height=280,interactive=False):
    controls=''
    if interactive:
        controls='<div class="reason-controls" aria-label="逐步查看推理">'+''.join(f'<button type="button" data-reason-step="{i}" aria-pressed="{str(i==0).lower()}">{text}</button>' for i,text in enumerate(['① 已写出的事实','② 加上定义','③ 推断出的类型']))+'</div>'
    svg='<defs><marker id="'+id+'-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--muted)"/></marker></defs>'+svg.replace('<path d="M', '<path marker-end="url(#'+id+'-arrow)" d="M')
    return f'<figure class="fig reasoning-figure" id="{id}" data-step="0"><figcaption><b>{title}</b><span class="tag t-obj">教学示意</span></figcaption>{controls}<div class="svgbox"><svg class="logic-svg" viewBox="0 0 1000 {height}" role="img" aria-label="{title}">{svg}</svg></div><p class="cap">{caption}</p></figure>'

def classification_figure():
    svg=node(20,25,300,'已写出的事实',['RSTR_JY implements RSTR','RSTR 是 PriceDescriptor','RSTR_JY 没有写类型'])
    svg+=node(355,25,300,'两条规则',['定义域：主语是计算实现','等价类：再实现一个价格指标'],kind='rule',step=1)
    svg+=edge(322,79,353,79,'',step=1)
    svg+=node(690,25,290,'推断出的类型',['FactorImplementation','以及 PriceImpl'],kind='inferred',step=2)
    svg+=edge(657,79,688,79,'',kind='inferred',step=2)
    svg+=node(155,175,690,'程序在做什么',['先由定义域得到计算实现，再由等价类得到 PriceImpl'],kind='rule',step=1)
    return figure('owl-classification','从已有事实到自动分类',svg,'实线蓝框是显式事实，琥珀框是规则，绿色虚线框是推断。RSTR_JY 的两条类型都没有手写；结论与 HermiT 的实际运行一致。',290,True)

def relation_figure():
    svg=node(20,25,270,'Value',['风格大类'])+node(365,25,270,'BookToPrice',['风格因子'])+node(710,25,270,'BTOP',['描述子'])
    svg+=edge(292,65,362,65,'composedOf')+edge(637,65,707,65,'composedOf')
    svg+=node(230,160,540,'传递规则推出',['Value composedOf BTOP；它是组成关系，不是子类关系'],kind='inferred')
    svg+=node(20,280,270,'RSTR_JY',['具体实现'])+node(365,280,270,'RSTR',['描述子'])+node(710,280,270,'MomentumFactor',['风格因子'])
    svg+=edge(292,320,362,320,'implements')+edge(637,320,707,320,'partOf')
    svg+=node(230,415,540,'属性链推出',['RSTR_JY contributesTo MomentumFactor'],kind='inferred')
    return figure('owl-relations','两种关系推理：多级组成与属性链',svg,'上半图沿同一种 composedOf 关系传递；下半图把 implements 与 partOf 两种关系接起来，形成 contributesTo。不会因此算出因子收益。',525)

def conflict_figure():
    svg=node(20,30,285,'输入：RSTR_TS',['adjustment = DiffAdj','又加入 adjustment = RatioAdj'])
    svg+=node(355,30,290,'同时成立的两条公理',['adjustment 最多一个值','DiffAdj 与 RatioAdj 明确不同'],kind='rule')
    svg+=node(695,30,285,'HermiT：不一致',['不存在同时满足这些断言','与公理的解释'],kind='conflict')
    svg+=edge(308,75,352,75)+edge(648,75,692,75,kind='conflict')
    svg+=node(180,180,640,'为什么必须写“两个值不同”？',['对象属性有两个名字时，函数性可能要求它们是同一个体；','明确声明 DifferentIndividuals，才能排除这种解释。'],kind='rule')
    return figure('owl-conflict','矛盾从哪里来：函数属性 + 不同个体',svg,'错误样本在 conflict.ttl 中注入。单纯看到两个 IRI 不足以得出矛盾；本例已经声明它们互不相同。',330)

def missing_figure():
    svg=node(20,30,300,'同一份数据：RSTR_LEGACY',['已推为 PriceImpl','没有显式 adjustment 值'])
    svg+=node(360,30,285,'OWL 的问题',['能否存在一种解释','满足“恰好一个值”？'],kind='rule')
    svg+=node(700,30,280,'OWL：仍可一致',['可以有一个尚未命名的值','未能证明缺值就是矛盾'],kind='inferred')
    svg+=edge(323,75,357,75)+edge(648,75,697,75,kind='inferred')
    svg+=node(360,185,285,'SHACL 的问题',['当前数据中有没有写出','至少一个 adjustment 值？'],kind='rule')
    svg+=node(700,185,280,'SHACL：不通过',['显式计数为 0','违反 minCount = 1'],kind='conflict')
    svg+=edge(170,120,357,224)+edge(648,224,697,224,kind='conflict')
    return figure('owl-missing','同样缺一个字段，OWL 与 SHACL 为什么结论不同',svg,'OWL 检查公理的一致性，SHACL 检查当前数据是否满足指定形状。BTOP_TEAM_X 的 PIT 缺项同理；完整报告有两条违规。',320)


def first_chapter(old):
    four=re.search(r'<h3>四类构成要素.*?(<div class="tbl">.*?</table></div>)',old,re.S).group(1)
    four=four.replace('贵州茅台、沪深300、某次业绩预告','某家公司、某个指数、某次业绩预告').replace('“每只 A 股至少属于一个申万行业”“事件只能指向已存在的公司”“成分关系在生效区间内有效”','逻辑公理：“定义”与“实现”互斥；数据完整性及时间有效性由 SHACL / 程序另行检查')
    # 保留母版三栏图，但改为概念分工示意，避免把它写成标准历史阶段。
    conceptual=re.search(r'<h3>从学术本体.*?(<div class="fig">.*?</svg>\s*</div>\s*<div class="cap">.*?</div>\s*</div>)',old,re.S).group(1)
    conceptual=conceptual.replace('从学术本体到知识图谱再到操作化本体的三步演进','本体定义、知识图谱与操作化应用的分工').replace('图 1　本体的三步演进。','图 1　分工示意。').replace('本文的主角是第三阶段，但它的词汇表来自前两阶段。','三者可同时存在；图中的箭头表示本文的讲解顺序，不代表公认的历史阶段。')
    out='''<h2 id="what"><span class="n">01</span>本体论是什么：从哲学问题到计算机模型</h2>
<div class="callout takeaway"><b class="h">一句话结论</b>哲学追问存在与范畴；计算机本体为一个明确领域建立可共享、可计算的概念与规则。</div>
<h3>先分清：哲学问题与工程任务</h3>
<h4>哲学里的 ontology：讨论“什么存在”</h4>
<p>在哲学中，本体论讨论存在、存在者及其基本范畴与关系。例如：“对象与属性是什么关系？”“一个事件和一个持续存在的事物有什么区别？”这里讨论的是我们如何理解世界，问题范围可以很广。</p>
'''+cite('philosophy')+'''
<h4>计算机里的 ontology：为特定任务明确约定“我们建模什么”</h4>
<p>计算机工程借用这个词，关注一个限定领域：为了让多个系统共享知识，要明确表示哪些概念、怎样关联、哪些陈述可以同时成立。例如，量化研究需要区分“因子定义”和“某个数据源的因子实现”。</p>
<p>这是一项有目的的建模工作。它与哲学共享对概念和关系的关注，但不能从“讨论存在”直接跳到“软件自动理解世界”。本文后面的“本体”均指计算机中的领域模型。</p>
'''+cite('gruber')+'''
<h3>为什么金融研究需要这种模型</h3>
<p><b>词语歧义：</b>问“苹果的营收”时，需要把词语映射到明确的公司对象。<b>同名不同义：</b>两套“12 个月动量”可能采用不同公式，两份“归母净利润”可能属于不同报告期或版本。</p>
<p>本体提供明确的候选概念、身份和关系。把自然语言映射到哪个对象，仍需实体匹配、规则、模型或人工审核；单独放置一个本体文件不会自动完成理解。</p>
<h3>经典定义：四个关键词分别约定什么</h3>
<p>Gruber（1993）将计算机本体表述为对概念化的明确规范说明；Studer 等（1998）使用“共享概念化的形式化、明确规范说明”这一常用定义。下面是面向本稿的中文解释。</p>
'''+table(['关键词','含义','量化教学例子'],[
('概念化','为当前问题做抽象，挑选有用的概念和关系','区分描述子、实现、数据商'),
('明确','把约定写出来，便于共同检查','复权方式与 PIT 标记有明确字段'),
('形式化','用具有明确语义的表示方式，使机器能处理','OWL 表达类、属性、公理并支持逻辑推理'),
('共享','让使用方就约定达成共识；范围可以是团队或行业','团队统一描述子 ID；跨机构复用 FIBO 词条')])+cite('gruber','studer')+'''
<h3>模型里有哪些东西：类、个体、属性、公理</h3>
<p data-track-only="quant">类定义类型，个体承载事实，属性连接对象或数值，公理说明允许怎样解释这些事实。</p>
<p data-track-only="equity">先定研究分类，再放具体对象和资料，连上关系，最后写清哪些判断成立、哪些说法相互矛盾。</p>
'''+four+cite('owl')+'''
<h3>把规则与事实分开：T-Box / A-Box</h3>
'''+table(['层次','本例内容','机器能做什么'],[
('T-Box：类型与定义','PriceDescriptor 是 Descriptor 的子类；PriceImpl 的分类条件','确定概念含义和分类条件'),
('A-Box：个体与断言','RSTR 是价格描述子；RSTR_JY implements RSTR','结合定义推出 RSTR_JY 的类型')])+'''
<p>这里按“规则层 / 事实层”建立直觉。严格的描述逻辑术语还可以把角色（关系）公理单列为 R-Box；本稿将它们与类型定义放在同一个本体文件讲解。第 06 章图谱是类型蓝图，RSTR_JY、V1 等才是具体实例。</p>
<h3>推理是什么：沿已写出的逻辑推出新陈述</h3>
<p>事实写了“RSTR_JY 实现 RSTR”，规则写了“implements 的主语属于 FactorImplementation”，RDFS 可以推出 RSTR_JY 的类型。再加上 OWL 的类定义，可进一步归为 PriceImpl。</p>
<p><b>这个结论来自事实和公理。</b>它不验证原始行情是否真实，也不会自行补齐业务字段。定义域与值域用于推类型；查缺项交给 SHACL。第 02 章用同一组数据逐步演示。</p>
'''+cite('rdfs','owl')+'''
<h3>本体、知识图谱、操作化应用怎样配合</h3>
<p>本体规定概念及其含义；知识图谱组织具体事实；操作化应用再接上计算、受控写操作与留痕。这个分工有助于理解本文，三者并不是互相取代的三个发展阶段。OWL 本体本身也可以包含具体个体与断言。</p>
'''+conceptual+'''
<p>Google 在 2012 年发布 Knowledge Graph 时使用 “Things, not strings”；DBpedia 同时提供本体及按它组织的数据。Palantir 官方则把对象、属性、链接与操作、函数等一起用于业务执行。本文借用这个操作化思路设计金融教学模型。</p>
'''+cite('google','dbpedia','palantir')+'''
<h3>与数据库比较：看职责，不按产品贴标签</h3>
'''+table(['关注点','关系数据库 / 数仓','知识图谱','操作化应用'],[
('主要表达','行、列、键与关联；也能承载语义约定','实体、关系与事实；可配本体','对象查询、计算与业务操作'),
('逻辑与校验','约束、SQL、应用程序','可用 OWL 推理、SHACL 校验；取决于技术栈','组合校验、权限与业务程序'),
('写入和权限','可以有细粒度权限、事务和写入接口','可以更新图，也可以有细粒度权限','将合法操作与审计显式设计出来'),
('本稿怎么用','ClickHouse 存储版本化时序','RDF / OWL 表达少量元数据','Python 计算，动作日志展示留痕')])+'''
<p class="evidence">上表是本文按职责做的比较。权限、事务与更新能力取决于具体系统，不能由“数仓”或“图谱”这两个名称推断强弱。</p>
<div class="callout"><b class="h">另一种常见讲法：本体 = 业务地图</b><p>“有统一名称、关系和规则的业务地图”能建立直觉；本章再用“共享、明确、形式化”说明它怎样成为机器可处理的约定。</p></div>
'''
    return out


def owl_content(old):
    # 原代码保留在相应解释之后；九条能力的标题提升为实际 h4。
    axioms=re.findall(r'<details><summary>(\d+)\. (.*?)</summary>(.*?)</details>',old,re.S)
    assert len(axioms)==9, '九条 OWL 公理未完整找到'
    intros={
      1:('两个名字不同，不代表两个对象已被证明不同。','RatioAdj / DiffAdj 是两个 IRI。','显式 AllDifferent 声明它们互不相同。','后续才能用这个差异检出矛盾。'),
      2:('Functional 是“至多一个值”，不是“必须填写一个值”。','RSTR_TS 已有 DiffAdj。','adjustment 为函数属性，并且 DiffAdj 与 RatioAdj 不同。','再写 RatioAdj 时，本体不一致；不填写时不一定矛盾。'),
      3:('DisjointWith 规定同一个体不能同时落入两类。','定义与实现被建模为两类对象。','FactorDefinition 与 FactorImplementation 互斥。','误把一个实现同时标为定义时发生矛盾；这是本例的建模约定。'),
      4:('Transitive 沿同一种关系推出间接关系。','Value 包含 BookToPrice，BookToPrice 包含 BTOP。','composedOf 被声明为传递属性。','推出 Value 包含 BTOP；BTOP 仍不是 Value 的子类。'),
      5:('InverseOf 用一个方向的事实推出反向事实。','BookToPrice composedOf BTOP。','partOf 与 composedOf 互为逆属性。','推出 BTOP partOf BookToPrice。'),
      6:('属性链连接多种关系，不是把所有边都当成传递边。','RSTR_JY implements RSTR；RSTR partOf MomentumFactor。','implements 接 partOf，可推出 contributesTo。','RSTR_JY contributesTo MomentumFactor；再结合组成传递可到 Momentum。'),
      7:('some 表示“至少存在一个”；等价类让满足条件的个体自动归类。','RSTR_JY 是一个实现，且它实现的 RSTR 属于 PriceDescriptor。','PriceImpl 等价于“实现 AND 至少实现一个价格描述子”。','推出 RSTR_JY 是 PriceImpl。FundamentalImpl 按基本面描述子同理。'),
      8:('value 是指定值条件；不是给数据补一个默认值。','BTOP_JY_PIT 明确写 true；BTOP_TS_LATEST 明确写 false。','PITImpl / NonPITImpl 分别以 true / false 为分类条件。','分别归类；BTOP_TEAM_X 没填，不会自动归入任一类。'),
      9:('exactly 1 规定逻辑上的数量，不要求数据库已写出那个值。','RSTR_LEGACY 被归为 PriceImpl，却没填 adjustment。','每个 PriceImpl 恰好有一个 adjustment。','OWL 允许一个尚未知名的值；显式字段完整性仍由 SHACL 检查。'),
    }
    out='''<h3>OWL：用逻辑公理表达定义，交给推理机解释</h3>
<p>OWL 是 Web Ontology Language，是一种具有形式语义的本体语言。它给类、属性、个体之间的声明赋予明确含义；推理机据此推导隐含陈述、检查逻辑一致性。OWL 文件中的公理也可以用 RDF/Turtle 表示。</p>
<p>本例用 OWL 2 DL 和 HermiT 演示较完整的类限制；owlrl 用于规则闭包。OWL（2004）与 OWL 2（2009）的区别、不同语法和子语言可在 W3C 文档中查到。可判定性适用于满足限制的 OWL 2 DL，不意味着任意 OWL Full 图都能获得同样保证。</p>
'''+cite('owl','syntax')+'''
<h4>先读懂一次推理：事实 → 定义 → 新类型</h4>
<p data-track-only="quant">RSTR_JY 的名称不参与本例分类。implements 关系、RSTR 的已知类型和 PriceImpl 的等价定义，才是推理依据。</p>
<p data-track-only="equity">像给研究资料归档：先知道它实现的是哪类指标，再按明确规则分组；分组依据可以逐条指出。</p>
'''+classification_figure()+'''
<p>读图时先看蓝框中的事实，再展开定义，最后看绿框。下面九种表达能力逐个解释这个模型里“为什么能推”和“什么不能推”。</p>'''
    for num,title,content in axioms:
        i=int(num);lead,fact,rule,result=intros[i]
        out+='<h4>'+title+'</h4><p>'+lead+'</p>'+table(['已有事实','定义 / 公理','可得到的结论'],[(fact,rule,result)])
        if i==2:out+=conflict_figure()
        if i==6:out+=relation_figure()
        if i==7:
            out+=table(['写法','方向','在这里意味着什么'],[
                ('PriceImpl SubClassOf 条件','PriceImpl → 条件','归入 PriceImpl 的个体必须满足条件；反向归类无此保证'),
                ('PriceImpl EquivalentTo 条件','PriceImpl ↔ 条件','满足条件就能归类，同时类内个体也满足这些条件')])
        out+='<details><summary>对照代码：Turtle 与 Manchester</summary>'+content+'</details>'
    out+='<h4>some、only、exactly：不要把三种条件读成同一句话</h4>'+table(['表达式','白话含义','不能据此认定'],[
        ('implements some PriceDescriptor','至少实现一个价格类描述子','所有实现对象都是价格类'),
        ('implements only PriceDescriptor','如果有实现对象，它们都属于价格类','一定存在一个实现对象'),
        ('adjustment exactly 1','逻辑上恰好一个 adjustment 值','数据文件一定已经把值写出来')])+cite('owl')
    out+='<h4>选哪种推理范围：DL 与 EL / QL / RL</h4>'+table(['范围','取舍','本例用途'],[
        ('OWL 2 DL / HermiT','允许较丰富表达，并要求满足语法及全局限制','分类与冲突检测'),
        ('OWL 2 EL','适合大类层次与存在关系，表达能力受限','用于说明选型，不声称本例整体属于 EL'),
        ('OWL 2 QL','面向可改写为关系数据库查询的推理任务','用于说明选型'),
        ('OWL 2 RL / owlrl','适合按规则物化可推出事实','本例先推类型，再供 SHACL / SPARQL 使用')])
    out+='<p>composedOf、partOf、contributesTo 在本例中是非简单对象属性，不能套用这里的基数限制。adjustment / vendor 是简单对象属性；usesPIT 是数据属性。HermiT、Pellet、ELK 是不同推理机，ELK 面向 EL；运行本 Demo 用的是 HermiT。</p>'+cite('syntax','profiles')
    out+='<h4>把图解与实际运行对上</h4>'+output('owl_demo_02_reason_hermit.txt','HermiT 实际输出：自动归类、血缘和错误注入')
    return out


def construction_steps(old):
    a=old.index('<h3>第 5 步就要写清的时间口径')
    time_part=old[a:]
    # 全章从头组织，原始时间案例仍保留在七步之后。
    out='''<h2 id="pit"><span class="n">08</span>本体构建：按七步把问题变成可验证的模型</h2>
<div class="callout takeaway"><b class="h">一句话结论</b>先列出要回答的问题，再复用词汇、建立模型、录入事实，最后用同一批问题检查结果。</div>
<p>视频的七步是本次模型的依赖顺序：<b>确定范围 → 复用 → 术语 → 类层次 → 属性与约束 → 实例 → 验证迭代</b>。本次问题最初来自 plan.md 的三个新案例；下面将它们显式编号，逐项对应到当前文件。构建过程中查来源、调试模型和验证会反复往返，并非七个只能执行一次的阶段。</p>
<p class="evidence">方法来源：<a href="reference/Ontology本体-视频全景解读(1).html">用户提供的视频整理稿，11:39 七步迭代</a>。下面的能力问题与模型选择为本教学项目的设计。</p>
<h3>第一步：确定范围，先列能力问题</h3>
<p>主线问题是：同一个动量指标，为什么会有多套实现，它们的配置、类型与结果怎样关联？CQ1–CQ3 与 CQ7 围绕这条主线；CQ4–CQ6 是后续扩展到消息、财报和事件关系的问题。下面的结果由查询、推理和计算得到。</p>
'''+table(['编号','我们最初要回答什么','模型需要给出什么'],[
('CQ1','RSTR_JY 与 RSTR_TS 实现了哪个基础指标，配置差在哪？','共同指向 RSTR；列出数据商与复权配置的不同'),
('CQ2','哪些是价格/基本面/PIT 实现？哪些字段没填，哪些公理相互冲突？','自动分类；定位缺失字段；识别互相矛盾的配置'),
('CQ3','哪些实现最终贡献到 Momentum 或 Value 大类？','沿“实现 → 基础指标 → 风格因子 → 大类”找到完整路径'),
('CQ4（扩展）','十份卖方文档讨论几个已确认事件？数值哪里冲突，谁先说？','按事件归并文档，比较同口径数值，再按发布时间排序'),
('CQ5（扩展）','2025-06-03 当时能看到哪一版 2024A 归母净利润？EP 有何不同？','选择当时可知的 V1，展示误用事后 V2 会怎样改变 EP'),
('CQ6（扩展）','只沿当时已披露且有效的关系，客户冲击会传给谁？','只得到有效关联公司 CO-B，并解释其他关系为何被排除'),
('CQ7','固定行情与公式，改变复权方式会不会改变简单动量？','对比两套复权结果，将差异追溯到具体配置')])+'''
<h3>第二步：复用已有本体，先核实 IRI 与含义</h3>
<p>实际使用的是 FIBO 2026Q2 的词汇摘取。复用包括“直接使用官方类”与“把自建类挂到官方上位类”两种；两者在第 06 章图中分开标记。</p>
'''+fibo_reuse_figure()+table(['本例的类','复用的 FIBO 上位类','在这条因子主线中的含义'],[
('FactorDefinition','StatisticalMeasure：统计度量','明确要衡量什么；PriceDescriptor 经 Descriptor 继承它，RSTR 属于价格指标'),
('FactorImplementation','Formula：公式','描述具体怎样计算；RSTR_JY、RSTR_TS 是不同配置的实现个体'),
('DataVendor','MarketDataProvider：市场数据提供者','描述计算使用的数据来源；JY、TS 是本例模拟数据商个体'),
('AdjustmentMethod / Pipeline','Formula：公式','分别描述复权规范与处理规范；RatioAdj 和 P1 是具体个体'),
('FactorValueTable','FinancialRecord：金融记录','表示结果表的元数据；FactorValues 指向表名及可知时间')
])+cite('fibo')+'''
<p>这些继承关系是本例的建模决定，不代表 FIBO 官方认可了一整套量化模型。每个官方词条的真实 IRI、定义和来源见 <a href="ontology_quant_demo/fibo/VERSION.txt">VERSION.txt</a>。</p>
<h3>第三步：整理术语，先解决同名不同义</h3>
'''+table(['术语 / ID','本项目约定的含义','有意区分什么'],[
('FactorDefinition / Descriptor','被约定的指标口径；描述子是其中一类','与数据商配置、计算实现区分'),
('FactorImplementation','某个数据源及参数下的计算规范','与抽象定义区分；数据商和配置要可比较'),
('Momentum / MomentumFactor','前者为大类，后者为其中的风格因子 ID','两个层级不能因英文同名合并'),
('RSTR / BTOP / HALPHA','参考资料中描述子的教学 ID','RSTR_* 数值脚本使用简化动量，HALPHA 只建术语'),
('PIT / knowledge_time','PIT 为本例显式标记；knowledge_time 为该版本在系统中可知的时刻','声明有 PIT 不等于已证明数据没有前视'),
('Document / Claim / Event','原文记录 / 某项有来源的陈述 / 被确认讨论的事件','三次转述不自动等于三份独立事实'),
('FinancialStatement / StatementVersion','同一公司报告期的财报 / 对这份财报的某个可知版本','报告期相同不代表可知时点相同')])+cite('cne6',note='术语参照；消歧 ID 与扩展类由本例定义')+'''
<h3>第四步：搭建类层次，分清 is-a、type、part-of</h3>
'''+table(['关系','实际例子','为什么不能混用'],[
('is-a：子类','PriceDescriptor → Descriptor → FactorDefinition → FIBO StatisticalMeasure','描述一个类的每个成员也属于上位类'),
('is-a：另一条分支','FactorImplementation → FIBO Formula；PriceImpl / FundamentalImpl 按条件分类','实现与定义互斥，不能把它们当同一类'),
('type：实例所属类型','RSTR a PriceDescriptor；甲证券实例 a FIBO BrokerageFirm','具体对象不是一个子类'),
('part-of：组成关系','Momentum composedOf MomentumFactor；MomentumFactor composedOf RSTR','本例这些节点是个体，组成关系不是子类关系')])+'''
<p>判断箭头时，可以分别读成“是一种”“是一个实例”“由它组成”。例如“价格指标是一种指标定义”成立，而“RSTR 是动量因子的一种子类”不符合本例的建模：RSTR 是被用来组成动量因子的基础指标个体。</p>
<h3>第五步：定义属性、逻辑公理与数据约束</h3>
'''+table(['层次','实际定义','回答哪个问题'],[
('对象属性','implements、vendor、adjustment、composedOf、partOf、contributesTo','CQ1 / CQ3：来源、组成和血缘'),
('数据属性','usesPIT、functionVersion、tableName、knowledgeTime；文档的指标、期间、数值等','CQ2 / CQ4 / CQ5：口径、证据与时点'),
('OWL：类型与一致性','domain / range、等价类、互斥、函数性、不同个体、传递与属性链、恰好一个值','CQ2 / CQ3：推出类型、发现冲突'),
('SHACL：显式字段完整性','vendor 恰好 1、implements 至少 1；价格类 adjustment 恰好 1；基本面 usesPIT 恰好 1','CQ2：按推断类型查漏'),
('SQL / Python：时间与计算','先过滤 knowledge_time 再选版本；关系同时检查披露时点与有效期；公式由 Python 计算','CQ5 / CQ6 / CQ7：防版本泄漏、计算结果')])+'''
<p><b>约束分工不能省略：</b>OWL 基数限制不等于显式字段必填；SHACL 检出坏样本也不意味着脚本已实现自动阻止所有业务入库。时间查询与数值公式没有交给 OWL 推理。</p>
<h3>第六步：录入实例与事实，包含故意留下的坏样本</h3>
'''+table(['实例数据','规模 / 关键 ID','填入哪些具体事实'],[
('因子元数据','6 个实现、2 个模拟数据商；RSTR_JY、RSTR_TS 等','RSTR_JY 实现 RSTR，使用 JY 和等比复权；另留两个缺项样本演示校验'),
('卖方信息','3 个券商、2 个公司、10 份文档、10 条 Claim，指向 3 个已确认事件','哪家券商何时发布哪份文档，陈述什么指标，讨论哪个事件'),
('财报版本','同一份 2024A 财报，两个版本 V1 / V2','分别记录利润、披露日期与可知时刻；V2 替代 V1 的新认识'),
('模拟行情与截面','13 个价格点含一次分红；12 只模拟股票的独立因子截面','行情用于比较复权；另一个截面用于演示去极值、标准化与残差化'),
('事件与关系','包含未来修订、未来披露关系和已失效关系的模拟样本','记录事件何时可知、企业关系何时有效，用来检验历史时点筛选')])+'''
<p>同一份财报与它的两个版本使用一致的标识。版本之间的关系由模型表达；“在某一天能取哪一版”的筛选由数据库查询完成。</p>
<h3>第七步：验证并回到能力问题，检查是否真的能回答</h3>
'''+table(['检查','真实运行结果','回到的问题'],[
('HermiT 分类 / 一致性','六个实现自动分类；缺字段仍一致；注入相互矛盾复权值后不一致','CQ2'),
('SHACL 类型相关校验','恰好两条缺项：RSTR_LEGACY / BTOP_TEAM_X','CQ2'),
('SPARQL 关联查询','配置差异、风格血缘、10 文档归 3 事件、2.0 / 2.8 数值冲突、首发比例','CQ1 / CQ3 / CQ4'),
('chDB 时点查询','当时只能取 V1；事后错误取 V2 会改变 EP 符号；只选出有效关系 CO-B','CQ5 / CQ6'),
('Python 计算','两种复权得到不同教学动量；独立截面执行截尾、标准化与残差化','CQ7')])+'''
<p>所有结果都已嵌入本文，可在第 02、09、10 章展开查看。若结果不符合预期，应回到术语、类层次或约束检查；若能力问题变了，也需要重新审视范围。</p>
'''
    out+='<h3>构建过程中要避开的三种错误</h3><ul><li>把组成当子类：RSTR 是 MomentumFactor 的组成描述子，不是其子类。</li><li>把实例当类：RSTR_JY 是一个实现个体，不能当作 FactorImplementation 的子类。</li><li>过度建模：先覆盖 CQ1–CQ7，再根据新问题扩展。</li></ul>'
    out+='<p class="evidence">以下时点处理表是本稿选定的回测设计口径，不是交易所规则汇编；实际交易日历、盘中执行时刻及数据接收延迟需另行记录。</p>'
    out+=time_part.replace('<h3>第 5 步就要写清的时间口径</h3>','<h3>展开第五步：时间口径为什么必须先设计</h3>')
    out+=cite('annual','correction',note='真实财报数字依据；日内可知时刻与市值为教学设定')
    return out


CSS = '''
/* 文档层级与可核对图解 */
h2{padding-top:28px;margin-top:44px;border-top:1px solid var(--line);border-bottom:0}
h3{font-size:21px;margin-top:32px;padding-bottom:0;border:0;line-height:1.5}
header.hero{border-bottom:0;padding-bottom:12px}h4{border:0}
.model-note{font-size:13px;line-height:1.8;color:var(--muted);margin:14px 0 22px}
#og .edge-label{display:block}#og .edge-label.active{font-weight:700}
h4{font:700 17px/1.6 var(--f-body);margin:24px 0 12px;color:var(--fg);scroll-margin-top:22px}
.heading-no{font:600 .75em var(--f-mono);color:var(--obj);margin-right:10px;white-space:nowrap}
.chapter-outline{margin:20px 0 26px;padding:14px 18px;border:1px solid var(--line);border-radius:10px;background:var(--surface)}
.chapter-outline b{font-size:13px;color:var(--muted)}.chapter-outline ul{display:grid;gap:5px;padding-left:0;list-style:none;margin:8px 0 0}.chapter-outline a{text-decoration:none;font-size:13.5px}
nav.toc a::before{content:none}nav.toc li{counter-increment:none}nav.toc .chapter-link{font-weight:600}
.evidence{font-size:12px;color:var(--muted);border-left:3px solid var(--line);padding-left:10px;margin:12px 0 18px;overflow-wrap:anywhere}
.evidence a{font-size:12px}.content-kinds{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.content-kinds .tag{white-space:normal}
.reasoning-figure{margin:22px 0}.reasoning-figure figcaption{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:0 0 12px}
.logic-svg .v-node rect{fill:var(--obj-soft);stroke:var(--obj);stroke-width:1.5}
.logic-svg .rule rect{fill:var(--evt-soft);stroke:var(--evt)}.logic-svg .inferred rect{fill:var(--act-soft);stroke:var(--act);stroke-dasharray:6 4}
.logic-svg .conflict rect{fill:var(--risk-soft);stroke:var(--risk)}.logic-svg .v-title{font:700 16px var(--f-body);fill:var(--fg)}
.logic-svg .v-note{font:13px var(--f-body);fill:var(--fg)}.logic-svg .v-edge path{stroke:var(--obj);stroke-width:2;fill:none}
.logic-svg .v-edge.inferred path{stroke:var(--act);stroke-dasharray:6 4}.logic-svg .v-edge.conflict path{stroke:var(--risk)}
.reason-controls{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.reason-controls button{border:1px solid var(--line);color:var(--fg);background:var(--sunk);border-radius:6px;padding:7px 10px;cursor:pointer;font:13px var(--f-body)}
.reason-controls button[aria-pressed="true"]{background:var(--obj-soft);border-color:var(--obj);color:var(--obj)}
.reasoning-figure[data-step="0"] [data-reveal="1"],.reasoning-figure[data-step="0"] [data-reveal="2"],.reasoning-figure[data-step="1"] [data-reveal="2"]{visibility:hidden}
.original-case summary h4{display:inline;font-size:17px;margin:0}.graph-origin-key{font-size:13px}.node-origin{font:9px var(--f-body);fill:var(--muted)}
@media(max-width:900px){nav.toc .top-level-list{display:block}h3{font-size:19px}h4{font-size:16px}}
@media print{.reasoning-figure [data-reveal]{visibility:visible!important}.chapter-outline{break-inside:avoid}.reason-controls{display:none}}
.build-flow{list-style:none;margin:8px 0 18px;padding:0;max-width:640px}
.build-flow li{position:relative;padding:0 0 26px;margin:0}
.build-flow li:last-child{padding-bottom:0}
.build-flow li:not(:last-child)::after{content:"↓";position:absolute;left:16px;bottom:2px;color:var(--obj);font-weight:700;line-height:1}
.stepcard{border:1px solid var(--line);background:var(--surface);border-radius:10px;padding:10px 14px 8px}
.stepcard .use{margin:0 0 4px;font:600 13px var(--f-mono);color:var(--obj)}
.stepcard b{font-size:16px}.stepcard .no{font:600 12px var(--f-mono);margin-right:8px;color:var(--muted)}
.stepcard p{margin:4px 0 0;font-size:14px}
pre{white-space:pre-wrap;overflow-wrap:anywhere}
'''

JS = '''
<script>
(function(){
 document.querySelectorAll('[data-reason-step]').forEach(function(btn){btn.addEventListener('click',function(){
   var fig=btn.closest('.reasoning-figure');fig.dataset.step=btn.dataset.reasonStep;
   fig.querySelectorAll('[data-reason-step]').forEach(function(b){b.setAttribute('aria-pressed',String(b===btn));});
 });});
 // 章内与左侧链接能自动打开其目标所在的折叠块。
 document.querySelectorAll('a[href^="#"]').forEach(function(a){a.addEventListener('click',function(){
   var target=document.getElementById(decodeURIComponent(a.hash.slice(1)));
   if(!target)return;var el=target.parentElement;
   while(el){if(el.tagName==='DETAILS')el.open=true;el=el.parentElement;}
 });});
})();
</script>
'''


def hierarchy(body):
    """正文保留三级编号与章内目录，左侧仅展示大章节。"""
    body=re.sub(r'(<details class="case original-case" id="c\d"><summary>)(.*?)(</summary>)',r'\1<h4>\2</h4>\3',body)
    pieces=re.split(r'(?=<h2 id=")',body); chapters=[]; rebuilt=[pieces[0]]
    for chapter in pieces[1:]:
        m=re.match(r'<h2 id="([^"]+)"><span class="n">(\d+)</span>(.*?)</h2>',chapter,re.S)
        assert m,chapter[:200]
        id,number,title=m.groups();n=int(number);sub=0;third=0;items=[]
        def number_heading(match):
            nonlocal sub,third
            level=int(match[1]);attrs=match[2];content=match[3]
            if level==3:sub+=1;third=0;num=f'{n}.{sub}'
            else:
                assert sub>0,f'{id}: h4 缺少 h3 父标题'
                third+=1;num=f'{n}.{sub}.{third}'
            heading_id=f'{id}-s{sub}'+(f'-t{third}' if level==4 else '')
            attrs=re.sub(r'\s+id="[^"]*"','',attrs)
            plain=re.sub('<[^>]+>','',content)
            items.append((level,heading_id,num,plain))
            return f'<h{level}{attrs} id="{heading_id}"><span class="heading-no">{num}</span>{content}</h{level}>'
        # 图谱 JS 里的运行时 h5 字符串不参与文档标题。
        chapter=re.sub(r'<h([34])([^>]*)>(.*?)</h\1>',number_heading,chapter,flags=re.S)
        if items:
            outline='<nav class="chapter-outline" aria-label="'+number+' 章内目录"><b>本章内容</b><ul>'+''.join(f'<li><a href="#{iid}">{num} {text}</a></li>' for level,iid,num,text in items if level==3)+'</ul></nav>'
            first=chapter.index('<h3');chapter=chapter[:first]+outline+chapter[first:]
        chapters.append((id,number,title,items));rebuilt.append(chapter)
    body=''.join(rebuilt)
    nav='<ol class="top-level-list">'
    for id,number,title,items in chapters:
        if id=='references':continue
        nav+=f'<li><a class="chapter-link" href="#{id}">{number} {title}</a>'
        nav+='</li>'
    nav+='</ol>'
    body=re.sub(r'(<nav class="toc"[^>]*>.*?)(<ol>.*?</ol>)',lambda m:m[1]+nav,body,count=1,flags=re.S)
    return body


def graph_sources(body):
    """第一章同一模型的交互展开：类、个体和实际元数据关系。"""
    import json
    specs=[
      ('PriceDescriptor',180,95,'价格指标 · 类','FactorDefinition 的一种，经 Descriptor 继承；RSTR 属于这个类。','PriceDescriptor → Descriptor → FactorDefinition → FIBO StatisticalMeasure','类定义','类'),
      ('FactorImplementation',500,95,'计算实现 · 类','用 implements 关联指标，用 vendor、adjustment、functionVersion 等描述计算规范。','FactorImplementation → FIBO Formula','类定义','类'),
      ('DataVendor',820,95,'数据商 · 类','JY 与 TS 都属于这一类。名称与本例配置分开理解。','DataVendor → FIBO MarketDataProvider','类定义','类'),
      ('RSTR',180,285,'动量基础指标 · 个体','属于 PriceDescriptor；RSTR_JY 与 RSTR_TS 都通过 implements 指向它。这里保留指标 ID，数值演示采用简单动量公式。','所属类 PriceDescriptor → Descriptor → FactorDefinition → FIBO StatisticalMeasure','基础指标','个体'),
      ('RSTR_JY',500,285,'计算实现 · 个体','implements = RSTR；vendor = JY；adjustment = RatioAdj；functionVersion = simple_momentum_v1。数据里没写类型：定义域推出 FactorImplementation，等价类再推出 PriceImpl。','所属类 FactorImplementation → FIBO Formula','一套具体配置','个体'),
      ('JY',820,285,'数据商 · 个体','RSTR_JY 的 vendor 指向 JY。本例配置为模拟，不代表聚源产品的实际算法。','所属类 DataVendor → FIBO MarketDataProvider','模拟数据源标签','个体'),
      ('FactorValues',180,485,'结果表 · 个体','tableName = onto.factor_value；knowledgeTime = 2025-06-03 16:00:00 +08:00。outputTable 关联结果表的元数据，具体数值由程序写入和计算。','所属类 FactorValueTable → FIBO FinancialRecord','结果表的元数据','个体'),
      ('P1',500,485,'处理流程 · 个体','由去极值、标准化、残差化三个步骤组成。第 05 章在独立的模拟股票截面上演示，不把单只股票的动量直接当成整个截面。','所属类 Pipeline → FIBO Formula','处理规范','个体'),
      ('RatioAdj',820,485,'等比复权 · 个体','属于 AdjustmentMethod。RSTR_JY 使用它，RSTR_TS 则使用 DiffAdj（等差复权），比较结果见第 05 章。','所属类 AdjustmentMethod → FIBO Formula','复权方式','个体'),
    ]
    nodes=[dict(id=i,x=x,y=y,display=i,k='obj' if kind=='类' else 'evt',props=meaning,fibo=origin,origin=label,status=kind) for i,x,y,label,meaning,origin,role,kind in specs]
    data=re.search(r'var nodes=(\[.*?\]);',body,re.S)
    body=body[:data.start(1)]+json.dumps(nodes,ensure_ascii=False)+body[data.end(1):]
    edges=[['RSTR','PriceDescriptor','属于类'],['RSTR_JY','FactorImplementation','推断类型'],['JY','DataVendor','属于类'],['RSTR_JY','RSTR','implements · 实现'],['RSTR_JY','JY','vendor · 数据商'],['RSTR_JY','RatioAdj','adjustment · 复权'],['RSTR_JY','P1','pipeline · 处理流程'],['RSTR_JY','FactorValues','outputTable · 结果表']]
    body=re.sub(r'var edges=\[.*?\];',lambda m:'var edges='+json.dumps(edges,ensure_ascii=False)+';',body,count=1,flags=re.S)
    a=body.index('  function show(n){');b=body.index('  nodes.forEach(function(n){',a)
    body=body[:a]+"""  function show(n){
    gs.forEach(function(g){g.classList.toggle('sel',g.dataset.id===n.id);});
    edgeLabels.forEach(function(e){var active=e.ids.indexOf(n.id)>=0;e.el.classList.toggle('active',active);e.shape.setAttribute('stroke',active?'var(--link)':'var(--line)');});
    info.innerHTML='<h5>'+n.id+' · '+n.status+'</h5><dl><dt>在同一模型中的含义</dt><dd>'+n.props+'</dd><dt>语义继承路径</dt><dd>'+n.fibo+'</dd></dl>';
  }
"""+body[b:]
    body=body.replace('t.textContent=n.id;g.appendChild(t);',"t.textContent=n.id;g.appendChild(t);var label=el('text',{x:n.x,y:n.y+21,'text-anchor':'middle','font-size':10,fill:'var(--muted)'});label.textContent=n.origin;g.appendChild(label);")
    body=body.replace("show(byId['Event']);","show(byId['RSTR_JY']);")
    return body


def factor_graph_content():
    return '''<h3>展开第一章的模型：同一套指标怎样连接配置与结果</h3>
<p>继续看第一章的 <b>PriceDescriptor、FactorImplementation、RSTR 和 RSTR_JY</b>。上方仍是类，下方仍是具体个体；现在只在 RSTR_JY 周围补上它实际关联的数据商、复权方式、处理流程与结果表。</p>
<p>先读中间一行：<b>RSTR_JY 实现 RSTR，并使用数据商 JY</b>；再往下读：它采用 RatioAdj 等比复权、关联 P1 处理流程，并指向 FactorValues 结果表。蓝色表示类，琥珀色表示个体，与第一章相同。点击节点查看含义和继承路径。</p>
<div class="fig"><div class="graphwrap"><div class="svgbox"><svg id="og" viewBox="0 0 1000 570" role="img" aria-label="第一章因子模型的展开图：类、个体及配置关系"></svg></div><div id="nodeinfo" aria-live="polite"></div></div><div class="cap">同一个因子模型的展开。向上的边说明所属类型，横向与向下的边是个体之间的属性关系。结果表节点表示结果的元数据，计算由程序完成。</div></div>
'''+table(['第一章已经出现','本节增加什么','后文怎样继续使用'],[
('PriceDescriptor → RSTR','保留价格指标类与具体指标的归属','第 03 章根据它推断价格类实现'),
('FactorImplementation → RSTR_JY','补齐数据商、复权、版本、处理流程与结果表','第 03 章解释推理与缺项校验，第 05 章比较计算结果'),
('RSTR_JY implements RSTR','再配置一套 RSTR_TS：同样实现 RSTR，改用 TS 与 DiffAdj','第 05 章固定行情与公式，解释两种复权的数值差异')])+'''<p>接下来先说明这些类怎样借用 FIBO 的已有含义，再按七步还原这套模型的构建过程。财报与卖方消息放到后面的扩展案例，沿用这里的“类型—个体—关系—规则”方法。</p>'''


def refine_facts(chapters):
    # 产品术语与本稿自建应用层次分开，避免将教学分层误说成 W3C/产品标准。
    c=chapters['layers']
    c=c.replace('三层结构：语义、动能、动态','三个观察角度：语义、动能、动态应用')
    k=c.index('<div class="grid3">')
    c=c[:k]+'<h3>如何理解这三个观察角度</h3><p>Palantir 官方明确说明语义要素与动能要素，并支持模型与决策应用。为保留主稿的讲解顺序，本稿把情景模拟与 Agent 应用放在“动态应用”一栏；这不是 W3C 规定的三层标准，也不表示已在本 Demo 实现全部能力。</p>'+cite('palantir')+c[k:]
    c=c.replace('Dynamic · 动态层','Dynamic · 动态应用').replace('ERP、API、文件','数据接口、API、文件')
    chapters['layers']=c
    c=chapters['blocks'];i=c.index('<div class="tbl">');c=c[:i]+'<h3>业务构件与语义语言的对应</h3><p>左侧沿用主稿的操作化建模术语，右侧说明 OWL 可以表达什么。这里的对应是本稿解释性的映射，不是 FIBO 或 W3C 对全部业务构件的标准定义。</p>'+cite('palantir','owl')+c[i:]
    c=c.replace('<div class="callout"><b class="h">为什么说它是“决策中心”的建模</b>','<h3>为什么要给决策留痕</h3><div class="callout"><b class="h">本文的工程设计</b>')
    c=c.replace('这套“决策日志”是很多量化团队缺的东西。','本例用 action_log 演示这种留痕方式；是否需要更完整的审批与权限，应由实际业务问题决定。')
    c=c.replace('是很多量化团队缺的东西。','是本稿希望用 action_log 演示的设计目标。')
    chapters['blocks']=c
    c=chapters['graph'];pos=c.index('</h2>')+5
    c=c[:pos]+c[pos:].replace('<p>点击节点','<h3>先看来源，再看落地状态</h3><p>点击节点',1)
    legend='''<div class="callout graph-origin-key"><b class="h">图上怎样识别来源</b>
<p><b>FIBO 直接复用：</b>使用官方类的 IRI；Broker 已有实例，Security / Index 当前只在蓝图选型。</p>
<p><b>自建扩展：</b>使用 q: 类，再通过 subClassOf 接到 FIBO。特别是 <b>Factor → FactorDefinition → FIBO StatisticalMeasure</b>，不是 FIBO 官方直接定义的因子类。</p>
<p><b>仅规划：</b>保留主稿里的应用对象，当前 Demo 未声明对应类或功能。点击任何节点可见完整路径和实现状态。</p></div>'''
    c=c.replace('<div class="graphwrap">',legend+'<div class="graphwrap">')
    c+=cite('fibo',note='官方词条逐项来源见第 03 章；q: 继承路径以本地 quant_ext.ttl 为准')
    chapters['graph']=c
    c=chapters['events'];i=c.index('<p>');c=c[:i]+'<h3>事件对象：这里采用的字段约定</h3>'+c[i:]
    c=c.replace('<pre><code># Event','<p class="evidence">以下为本稿自建 schema：字段名称、时间精度、动作与角色均是设计约定。confidence 是模型分数示例，未经校准不能直接当作“为真概率”。</p><pre><code># Event')
    c=c.replace('多数量化库把事件存成一张宽表','若把事件只存成一张宽表')
    c=c.replace('# 人工把 LLM 抽取的事件确认为真','# 人工复核抽取结果并记录确认状态')
    c=c.replace('<div class="fig">','<h3>事件怎样进入决策流程</h3><div class="fig">',1)
    c=c.replace('图 4　事件在本体中的生命周期。','图 4　事件生命周期设计示意。')
    c+='<p class="evidence">当前 Demo 实际运行的是版本查询与模拟动作日志；图中的自动抽取、审批和成交回报尚未接入。图用于说明如何设计，不充当已实现功能清单。</p>'+cite('palantir')
    chapters['events']=c
    c=chapters['cases']
    c=c.replace('真实流水线先校验，再计算入表；本 Demo','建议的实际流水线应先校验、再计算入表；本 Demo')
    c=c.replace('本地 action_log 记录四步处理，没有真实下单；符号变化不等于策略收益或未来走势。','程序写入四条模拟 action_log；尚未实现抽取、审批或股票池状态机。符号变化只解释版本影响，不用于判断公司未来走势。')
    c=c.replace('由模型按角色学习系数。','方向与权重属于待样本外验证的研究设计。')
    c=c.replace('Ball &amp; Brown (1968)、Bernard &amp; Thomas (1989) 记录了盈余意外后股价持续漂移。A 股的强制业绩预告制度（深市、沪市对净利润大幅变动、亏损等情形的预告要求）提供了比正式财报更早的事件源。','Ball &amp; Brown (1968)、Bernard &amp; Thomas (1989) 是盈余信息与公告后价格反应的经典研究。本文把“业绩预告事件”作为研究设计示例，不在此概述各市场板块的现行业绩预告规则。')
    c=c.replace('覆盖分析师数（覆盖少的公司漂移更持久）','覆盖分析师数（检验覆盖度是否影响漂移，而非预设结论）')
    c=c.replace('事件日前的上升代表信息泄露或提前交易，这在 A 股预告前常见，也提醒你检查 <code>announce_time</code> 是否准确。','曲线由示意函数生成。事件前已有变化可能对应多种假设，单靠这张图不能证明信息泄露；实际研究还需核对时点、预期与其他信息。')
    c=c.replace('发现客户公司的收益能预测其供应商下个月的收益，原因是投资者对经济关联的注意力有限。','在其研究样本中发现经济关联企业间的收益可预测性，并检验投资者注意力约束的解释。该研究不能直接证明本例的 A 股策略有效。')
    c=c.replace('沪深300、中证500 等在每年 6 月和 12 月定期调样，名单通常提前约两周公布，生效日为当月第二个星期五的下一交易日。被动基金需要在生效日附近买入调入股票。','沪深300编制方案规定定期样本调整的实施时间；具体名单、实施日以相应官方公告为准。本例研究被动基金在调样附近的再平衡需求，不把“提前约两周”当成所有指数通用规则。')
    c=c.replace('预测阶段按概率持有，公告后到生效日之间常见价格提前反映，生效日后可能出现部分反转。','可将预测阶段、公告到生效期间、生效后的价格路径作为待检验假设；是否有超额收益与反转必须用数据验证。')
    c=c.replace('解禁事件的 <code>valid_time</code> 在几个月前就已知，减持计划需要预先披露。','解禁与减持的时间、限制及披露义务需按证券、股东身份和适用规则核对；本例只使用已经取得并记录来源的事件时间，不作统一法律结论。')
    c=c.replace('不同类型股东的减持动机不同：PE/VC 在解禁后浮盈大时减持意愿更强；实控人减持往往信息含量更高。','可以检验不同股东类型、浮盈与减持行为之间的关系；这里将它们作为候选特征，不预先断言哪类股东一定有更强动机或信息含量。')
    c=c.replace('对指数增强来说，这类事件更适合放进约束','本例选择把这类事件放进约束').replace('因为它主要用来规避左尾。','目的是展示风险过滤的设计方式，不预设它一定降低左尾风险。')
    c=c.replace('因为它们多半只是重复已有信息。','这是关于信息重复的研究假设，不能只凭先后次序判定独立性。')
    c=c.replace('（二阶，关联方资金占用、担保问题常在系内同时暴露）。','（二阶；属于本例设置的保守风险传播规则）。')
    c=c.replace('而成分往往滞后、过宽，且混入蹭概念的公司。','需要检查成分标签的更新时间、范围和证据，不能直接把概念标签等同于实际业务暴露。')
    c=c.replace('按“真实营收暴露”排序比按概念标签筛选更能区分核心标的与蹭热点的公司。','本例尝试用有来源的营收暴露替代单一概念标签；能否改善识别能力需要验证。')
    notes={1:cite('ball','bernard',note='研究背景来源；SUE 公式、持有期与分组为本稿教学设计'),2:cite('cohen',note='研究背景来源；下文的传播权重和方向为研究设计'),3:'<p class="evidence">日期事实见本例的指数编制方案与 S&P 官方公告链接；资金冲击公式及交易方式为教学假设。</p>',4:'<p class="evidence">下文 5% 阈值、20 日窗口和权重限制为教学设定，不是市场通用规则。</p>',5:'<p class="evidence">hit_rate、forecast_error 与 lead_ratio 是本稿选定的研究统计量；如何估计、去重与做样本外验证需要另行设计。</p>',6:'<p class="evidence">下面三条禁买与关联传播规则为本例设计，不是交易所强制规则，也不是已验证的收益结论。</p>',7:'<p class="evidence">受控词表、营收权重与相关度公式为本稿方案；模型候选仍需核对原文，不能由约束词表保证事实正确。</p>'}
    for n,note in notes.items():c=re.sub(r'(<details class="case original-case" id="c'+str(n)+r'">.*?</summary>)',lambda m:m[0]+note,c,count=1,flags=re.S)
    c=c.replace('不同分析师的信息含量差别很大。','可以检验不同分析师的历史记录是否带来信息含量差异。')
    chapters['cases']=c
    c=chapters['build'];c=c.replace('<p>本体建模','<h3>实现范围与工具分工</h3><p>本体建模',1)
    c=c.replace('<h3>通用事件研究函数（Interface 的价值：一份代码跑所有事件类型）</h3>','<h3>事件研究函数示意：原稿如何组织接口</h3><p class="evidence">这一段保留主稿的函数示意，未列入七个已运行脚本。实际回测还需明确盘中执行时刻、交易日历、缺失收益和窗口边界；不能把这段示例当成已验证的完整回测引擎。</p>')
    c+=cite('owl','shacl',note='语义与校验标准；SQL / Python 的实际行为以本地脚本及其输出为依据')
    chapters['build']=c
    c=chapters['limits'];c=c.replace('<ul>','<h3>研究与工程上需要验证什么</h3><ul>',1)
    c=c.replace('A 股供应链数据披露不完整（很多前五大客户只写“客户一”），需要大量清洗和推断，推断出来的边应带置信度。','若关系资料缺项或主体不能唯一识别，应保留原文、证据状态与不确定性；不能把推测边当成已确认事实。')
    c=c.replace('单一事件类型每年可能只有几十到几百个有效样本，按 magnitude 分十组后每组很薄。先看分组单调性和 2021 年后的稳定性，再谈 ICIR。','应先统计具体事件类型的有效样本量。样本少时不要机械分十组；训练期、样本外区间与稳定性检查要按实际数据设计。')
    c=c.replace('假设某供应商停产','假设某公司的关键客户需求下降')
    c+='<p class="evidence">本节属于研究设计与工程边界建议，不是关于某个策略收益或市场规律的实证结论。OWL 表达能力的限制依据 '+f'<a href="{SOURCES["profiles"][1]}">W3C 子语言规范</a>。</p>'
    chapters['limits']=c
    return chapters


def apply_revision(body):
    from roadshow_presentation import build_roadshow
    return build_roadshow()


def factor_map_figure():
    """因子本体。日或分钟写在接口上，不单列成一类。"""
    svg=node(390,16,220,'因子',['类'])
    svg+=node(230,128,540,'RSTR',['计算公式：末价 / 起点 − 1','风格：动量因子','数据类型：价格因子'],kind='rule')
    svg+=('<g class="v-edge fact"><path d="M500,82 L500,126"/>'
          '<text x="512" y="110" text-anchor="start" class="v-note">属于</text></g>')
    svg+=node(140,300,320,'聚源',['数据供应者','API：聚源接口','这条接口给出：日线'])
    svg+=node(540,300,320,'天软',['数据供应者','API：天软接口','这条接口给出：日线'])
    svg+=('<g class="v-edge fact"><path d="M300,236 L300,298"/>'
          '<text x="312" y="272" text-anchor="start" class="v-note">供数</text></g>')
    svg+=('<g class="v-edge fact"><path d="M700,236 L700,298"/>'
          '<text x="712" y="272" text-anchor="start" class="v-note">供数</text></g>')
    return figure('factor-map','因子本体',svg,'RSTR 是因子的一个成员。计算公式、动量因子、价格因子写在 RSTR 上。聚源和天软各用自己的接口供数。日线或分钟线写在这条接口上：这家实际给出日线，就写日线；有分钟线，才在这一格写上。',460)


def anatomy_figure():
    svg='''<g><rect x="10" y="12" width="980" height="408" rx="14" fill="var(--surface)" stroke="var(--line)"/>
<text x="32" y="40" class="v-title">规则层：三个类，各有一个名字</text>
<rect x="10" y="436" width="980" height="400" rx="14" fill="var(--surface)" stroke="var(--line)"/>
<text x="32" y="464" class="v-title">事实层：写下来的，和推出来的</text></g>'''
    svg+=node(30,56,300,'类：价格指标',['英文：PriceDescriptor','RSTR 的类型用这个名字'])
    svg+=node(670,56,300,'类：计算实现',['英文：FactorImplementation','“计算实现”只指这个类'])
    svg+=edge(668,100,332,100,'对象属性 implements')
    svg+=node(175,168,650,'规则 1 · 定义域',['implements 的定义域是 FactorImplementation','谁有这条关系，谁就是计算实现'],kind='rule')
    svg+=node(175,276,650,'规则 2 · 价格类实现',['英文：PriceImpl，不是计算实现的另一个名字','EquivalentTo：FactorImplementation','and (implements some PriceDescriptor)'],kind='rule')
    svg+=node(30,488,300,'已写：RSTR',['a PriceDescriptor','这个类型是直接标明的'],kind='rule')
    svg+=node(670,488,300,'已写：RSTR_JY',['implements = RSTR','另有 vendor、adjustment、functionVersion','没有写 a 任何类'],kind='rule')
    svg+=edge(668,532,332,532,'implements')
    svg+=node(145,660,710,'推出的类型，两处都没手写',['① 规则 1：RSTR_JY 是 FactorImplementation，即计算实现','② 规则 2：RSTR 是 PriceDescriptor，条件成立','所以 RSTR_JY 也是 PriceImpl，即价格类实现'],kind='inferred')
    svg+=edge(820,604,620,658,'推出',kind='inferred')
    return figure('ontology-anatomy','三个类名，以及 RSTR_JY 的类型从哪两条规则推出',svg,'蓝框是类，琥珀框是规则或已写事实，绿框是推理结果。计算实现 = FactorImplementation。价格类实现 = PriceImpl，由规则 2 定义。RSTR_JY 没有手写类型：规则 1 推出它是计算实现，规则 2 再推出它是价格类实现。vendor、adjustment、functionVersion 不参与这一步。指标定义与计算实现互斥是另一条公理，也不参与这一步。',850)


def compact_first_chapter():
    return '''<h2 id="what"><span class="n">01</span>本体是什么</h2>
<div class="callout takeaway"><b class="h">核心认识</b>本体把一个领域的概念、关系与规则明确表示出来，使不同系统和研究人员能够使用同一套含义。</div>
<h3>本体论与本体：两个领域中的定义</h3>
<p>同一个词，两边各有一个定义。</p>'''+table(['比较','哲学中的本体论','计算机里的本体'],[
('定义','研究存在什么，以及存在着的东西有哪些最一般的特征、彼此以什么关系相联。','把一个领域里共同使用的概念、关系和规则，写成明确的、机器可以按同一套含义处理的说明。'),
('示例','公司是持续存在的对象，一次并购是发生的一件事。要说明的是这两类东西是否存在，以及这件事怎样连到参与其中的公司。','价格指标是一类概念，RSTR 是其中一条。计算实现是另一类，RSTR_JY 实现 RSTR，并写明数据来自聚源、复权用等比。'),
])+'''
<h3>本体解决什么问题</h3>
<p>后文的“本体”均指计算机领域的本体。它既可以表示类型和规则，也可以包含具体对象及其事实。同一项研究换了数据源、换了团队，结果有时就对不上。问题可能出在数值，也可能是大家使用了不同的定义。</p>'''+table(['日常研究中的问题','需要明确的内容','本体如何组织'],[
('两张表都叫“动量因子”，数值却不同','窗口、滞后、复权、公式与数据源是否相同','把指标含义、计算实现和数据源分开记录'),
('同一套动量实现，今天重算与昨天不同','输入价格是否修订；当时使用哪个数据版本','保留同一条价格的不同版本及各自可知时间'),
('配置缺了复权方式，能否直接计算','类型是否明确、必需配置是否完整','通过类型推理与字段校验定位缺项')])+'''
<h3>经典定义中的四个关键词</h3>
<p>右边那一列可以拆成四件事：先选要表示哪些东西，再把约定写清楚，写成程序能按规则处理的形式，并且让用的人共用一套说法。</p>'''+table(['关键词','含义','量化例子'],[
('概念化','围绕问题，选择需要表示的事物及其关系','因子按大类、风格因子、基础指标排开；每条指标下可以有多套计算实现。信源、消息、事件是另一组事物'),
('明确','把约定写清楚，便于核对','说明动量窗口、复权方式、输入版本'),
('形式化','采用机器可以按明确语义处理的表示','用类、属性和公理表达分类与约束'),
('共享','让使用方使用同一套约定','统一指标编号及名称；复用行业术语')])+'''
<p>概念化选的是模型里要有哪些事物。因子这边要有风格大类、风格因子、基础指标，以及挂在指标下面的多套计算实现。消息这边要有信源、陈述和事件。窗口、复权、输入版本是把已经选中的计算实现写清楚，放在“明确”那一行。</p>
<h3>本体的组成与知识分层</h3>
<p>因子是一个类，RSTR 是它的成员，计算公式写在 RSTR 上。聚源和天软是数据供应者，各有自己的 API，用供数连到这个因子。日或分钟写在接口上，只写这条接口实际有的粒度。</p>'''+factor_map_figure()+'''
<div class="callout"><b class="h">PriceImpl 是集合，不是那一个价格实现</b><p>价格指标 PriceDescriptor 收的是指标：RSTR 和 HALPHA 都在里面。PriceImpl 收的是计算实现，条件是“它实现的指标属于价格指标”。图里现在是 3 个 RSTR_*。再加一套 HALPHA 的实现，也会进去。FundamentalImpl 收的是三个 BTOP_*。</p><p>进了 PriceImpl 的必须填一个复权方式；进了 FundamentalImpl 的必须填 usesPIT。规则写在类上。名字里的 JY 不参与归类。</p></div>
<p>下面只放大图中间的 RSTR_JY：类型没有手写，两条规则把它放进计算实现，再放进 PriceImpl。先把图里的名字分开：</p>'''+table(['中文','英文','在本例中是什么'],[
('计算实现','FactorImplementation','类。指一套计算规范。RSTR_JY 属于这个类，但是类型没有手写，由规则 1 推出。'),
('价格指标','PriceDescriptor','类。RSTR 直接标明属于这个类。'),
('价格类实现','PriceImpl','另一个类，不是“计算实现”的英文名。规则 2 把它定义为：是计算实现，并且 implements 至少一个价格指标。'),
('RSTR_JY','个体的名字','具体的一套规范，不是类。事实里没有写它属于哪个类。'),
])+'''
<p>再看这些名字怎样放在规则层和事实层：</p>'''+anatomy_figure()+table(['组成','图中的例子','属于哪一层'],[
('类 Class','价格指标 PriceDescriptor、计算实现 FactorImplementation、价格类实现 PriceImpl','T-Box：有哪些类型'),
('个体 Individual','RSTR、RSTR_JY、数据源 JY','A-Box：具体的对象'),
('属性 Property','implements 连接实现与指标；vendor 连接实现与数据源；数值属性连接对象与值','属性定义在规则层，具体取值在事实层'),
('公理 Axiom','规则 1：implements 的定义域是 FactorImplementation。规则 2：PriceImpl 等价于“计算实现，并且 implements some PriceDescriptor”。另有指标定义与计算实现互斥，不参与这次归类。','T-Box：如何从事实推出类型'),
])+'''
<div class="callout"><b class="h">为什么把“计算实现”建成类？</b><p>这里的计算实现是“一套可被单独管理的计算规范”：它实现哪个指标、用哪个数据商、采用什么复权方式和函数版本，都需要记录。<code>FactorImplementation</code> 是这一类规范的<b>类</b>；<code>RSTR_JY</code> 和 <code>RSTR_TS</code> 是两套具体规范，即<b>个体</b>；<code>implements</code>、<code>vendor</code>、<code>adjustment</code>、<code>functionVersion</code> 是描述它们的<b>属性</b>。</p><p>本例需要比较多套配置、追踪各自结果，因此单独建类更合适。如果只需要给指标附上一段公式文本，不需要独立身份、版本和关联结果，用一个“公式”属性即可。类或属性的选择取决于研究问题；本体中的计算实现描述计算规范，实际执行计算仍由程序完成。</p></div>
<p>RSTR_JY 被归入 PriceImpl，用的是上面两条规则，不是它的名字。</p>
<ol>
<li>事实只写了 RSTR_JY implements RSTR，以及 RSTR 的类型是 PriceDescriptor。RSTR_JY 没有写属于哪个类。</li>
<li>规则 1：implements 的定义域是 FactorImplementation。有这条关系，主语就是计算实现。因此推出 RSTR_JY 是 FactorImplementation。</li>
<li>规则 2：PriceImpl 等价于 FactorImplementation 并且 implements some PriceDescriptor。RSTR 是 PriceDescriptor，所以“至少实现一个价格指标”成立。两半都成立，因此推出 RSTR_JY 是 PriceImpl。</li>
</ol>
<p>第 03 章的运行结果是 <code>RSTR_JY: FactorImplementation, PriceImpl</code>，与这两步一致。只写规则 2、不写定义域的话，推不出“它是计算实现”，也就进不了 PriceImpl。</p>
<p class="model-note">这里将类型、关系与公理合称规则层。严格的描述逻辑中，关系公理也可单列为 R-Box；这不影响本图所说明的“规则与事实分开”。</p>
'''


def body_only(chapter):
    text=chapter[chapter.index('</h2>')+5:]
    return re.sub(r'^\s*<div class="callout takeaway">.*?</div>','',text,count=1,flags=re.S)


def chapter(id,number,title,claim,content):
    return f'<h2 id="{id}"><span class="n">{number:02}</span>{title}</h2><div class="callout takeaway"><b class="h">核心认识</b>{claim}</div>'+content


def fibo_brief():
    return '''<h3>FIBO 是什么，为什么可以复用</h3>
<p><b>FIBO</b> 全称 <b>Financial Industry Business Ontology</b>，中文可称“金融行业业务本体”。它把金融领域的概念、含义和关系组织成机器可以解释的模型，例如什么是公司、证券、合同和金融机构，以及它们怎样关联。</p>
<p>可以把它理解为金融领域共同使用的一套“术语与关系规范”：不仅给术语写定义，还用类、属性和公理表达这些定义。它由行业组织 EDM Association 与领域专家共同开发维护，并以开源方式发布。研究团队可以选取适合的部分，使不同系统对同一概念采用一致的含义。</p>'''+table(['先分清','具体含义'],[
('FIBO 提供什么','已经定义的金融概念和关系，以及机器可识别的标识。例如 BrokerageFirm 表示券商类型，StatisticalMeasure 表示统计度量，Formula 表示公式。'),
('研究团队还要做什么','判断这些定义是否符合自己的业务含义，补充本地研究概念、配置和规则，再填入具体公司、指标与计算实现。'),
('本例的范围','借用金融机构与统计概念作为共同基础；动量指标的层次、数据商配置、复权选择及验证规则由本例设计。FIBO 本身不提供本例的行情，也不替我们计算动量。')])+'''
<p><b>复用有两种常见方式：</b>含义已经合适时直接使用官方类；需要表达更具体的研究概念时，建立本地子类，并说明它属于哪个已有概念。</p>'''+table(['主线中的本地类','借用的已有含义','实例怎样接上'],[
('FactorDefinition','StatisticalMeasure：统计度量','RSTR 是 PriceDescriptor 的个体，经类层次归入指标定义'),
('FactorImplementation','Formula：公式','RSTR_JY 是一套具体计算规范，包含数据商、复权和函数版本'),
('DataVendor','MarketDataProvider：市场数据提供者','JY 是 RSTR_JY 关联的数据商个体')])+'''
<p>这条因子主线采用的是<b>自建类继承 FIBO</b>。例如 Factor 的完整路径为 <code>Factor → FactorDefinition → FIBO StatisticalMeasure</code>；这些量化扩展由本例定义。</p>
<details><summary>后续消息案例中的直接复用：券商</summary><p>后文的甲、乙、丙证券直接以 FIBO 的 BrokerageFirm 为类型，没有另建同义的券商类。它用于说明另一种复用方式；当前因子主线继续使用上表中的三个类。</p></details>

<p>图中的 <code>q:</code> 表示本例命名空间。<code>Factor</code>、<code>Descriptor</code> 等扩展类不是 FIBO 直接提供的量化模型；完整继承路径可点击节点查看。</p>
'''


def fibo_reuse_figure():
    svg='<text x="178" y="28" text-anchor="middle" class="v-title">FIBO 已有的类</text><text x="498" y="28" text-anchor="middle" class="v-title">本例扩展的类</text><text x="828" y="28" text-anchor="middle" class="v-title">本例的具体个体</text>'
    svg+=node(35,65,285,'StatisticalMeasure',['统计度量'])
    svg+=node(355,65,285,'FactorDefinition',['指标定义'],kind='rule')
    svg+=node(685,65,285,'RSTR',['动量基础指标','属于 PriceDescriptor'],kind='inferred')
    svg+=edge(352,107,323,107,'',kind='fact')
    svg+=edge(682,107,643,107,'',kind='inferred')
    svg+='<text x="500" y="192" text-anchor="middle" class="v-note">RSTR 属于 FactorDefinition；本例还将它细分为价格指标，供后续自动分类使用。</text>'
    svg+=node(35,235,285,'Formula',['公式'])
    svg+=node(355,235,285,'FactorImplementation',['带数据源与参数的计算规范'],kind='rule')
    svg+=node(685,235,285,'RSTR_JY',['采用 JY 与等比复权','的一套具体计算实现'],kind='inferred')
    svg+=edge(352,277,323,277,'',kind='fact')
    svg+=edge(682,277,643,277,'',kind='inferred')
    svg+='<text x="500" y="362" text-anchor="middle" class="v-note">FactorImplementation 是 Formula 的子类；RSTR_JY 是 FactorImplementation 的个体。</text>'
    return figure('fibo-reuse','同一套因子模型怎样继承 FIBO 的概念',svg,'左列是已有的金融概念，中列是本例的扩展类，右列是具体个体。箭头指向上位类或所属类型；本地类层次可按研究问题简化。',395)



def persist_sources(refs, fibo_html):
    """用户要求：文献和引用集中保存到根目录 sources.md。"""
    from html import unescape
    links={url:label for label,url in SOURCES.values()}
    for url,label in re.findall(r'<a href="([^"]+)">(.*?)</a>',refs+fibo_html,re.S):
        if url.startswith(('https://','http://','reference/')):
            links[url]=unescape(re.sub('<[^>]*>','',label))
    text='''<!-- roadshow-sources:start -->
## 《本体论与量化研究》资料与表述边界

本节对应 `ontology-quant-roadshow.html`。HTML 不再展示引文、外链与参考文献区，事实依据在这里集中记录；保留示例假设和实际实现范围的说明。

### 章节与依据的对应

| 章节 | 依据与范围 |
|---|---|
| 01 本体是什么 | 哲学背景参照 SEP；计算机定义参照 Gruber 1993、Studer 等 1998；组成与推理参照 W3C。量化场景和 T-Box / A-Box 图为自建示例。 |
| 02 量化本体怎样构建 | 七步迭代来自用户提供的 Ontology 视频稿 11:39。FIBO 词条取自 2026Q2 发布版，29 项逐词条记录仍保存在 Demo 的 fibo/VERSION.txt。继承关系与能力问题为本例设计。 |
| 03 OWL 表达与推理 | RDF / RDFS / OWL 2 / SHACL / SPARQL 的语义与边界参照 W3C；图解为原创示意，类型和冲突结论与实际脚本输出对应。 |
| 04 时间口径 | 至纯科技 2026-024 公告、公司 2024 年报与 2025 年报；备用康佳公告。数据接收时刻、市值和调仓日为示例设定。 |
| 05 应用案例 | 因子层次参照 CNE6，处理方法参照国泰君安报告；EP 数字来自公告；卖方文档为人工构造。原七个事件策略仅说明研究设计，论文事实与示例参数分开。 |
| 06 从研究模型到业务操作 | 操作化概念参照 Palantir 官方资料；本体 / 知识图谱的关系参照 Google 原始公告及 DBpedia；动态应用分栏为讲解框架。 |
| 07 实现与边界 | 以实际本地脚本、保存的标准输出及各工具标准为依据。事件研究函数保留为未纳入运行验证的示意，完整状态机和 LLM 抽取尚未实现。 |

### “描述子 / Descriptor”术语说明

Descriptor 在本例所参考的 Barra CNE6 风险模型中，表示构成风格因子的基础指标（也可称细分指标）。例如 CNE6 第 13 页 Momentum 包含 Relative Strength 12-month（RSTR）和 Historical Alpha（HALPHA），原文明确使用 descriptor。

它不是所有量化研究统一采用的称呼，也不是本体语言的必备概念。本稿引入它是为了与这份模型资料和已有 Demo 的 Descriptor 类一致；普通解释先用“基础指标”，涉及代码时保留原标识。用户提供的国泰君安报告使用“大类因子 / 小类因子”等叫法，不能据此强行统一整个行业的词汇。

CNE6 第 3 页用于大类与风格因子层次，第 13 页用于 RSTR/HALPHA，第 18 页用于 Book-to-Price。BTOP 是本例沿用的缩写，亦见国泰君安报告第 7 页。数值脚本按用户确认采用简单价格比，不复刻 CNE6 RSTR。

### 可追溯来源索引

| 来源 | 用途 / 定位 |
|---|---|
'''
    for url,label in sorted(links.items()):
        # FIBO 每个词条的路径保留，不在正文重复长 IRI。
        text+=f'| [{label}]({url}) | 原始标准、文献、公告或本地输入；具体表述边界见上表及 Demo 来源记录。 |\n'
    text+='''
FIBO 逐项定义、上位类与取词路径：[Demo 来源明细](ontology_quant_demo/fibo/VERSION.txt)。

### 示例与已实现内容的边界

- 第一章图中的类、个体、属性与公理对齐 `ontology_quant_demo/ontology/quant_ext.ttl` 与 `data/factor_impls.ttl`；PriceImpl 分类与实际 HermiT 输出一致。
- FIBO 只摘取 IRI、名称、定义和命名直接父类，没有导入整套匿名限制及依赖公理；不能把教学模型的一致性等同于完整 FIBO 一致性。
- 财报原始值与更正值已核实；2023 年归母净利润仍为正，变号的是扣非归母口径；2024 年归母净利润由正转负。
- 页面七份运行输出保持原文。卖方 Claim 是人工标注，财报生命周期当前为模拟日志，没有接入 LLM 自动抽取与完整股票池状态机。
- 研究规则、阈值、图示收益曲线不当作经验事实或投资结论。正文已去掉泛化的权限比较、普遍市场规律与未经支持的“信息泄露”推断。

<!-- roadshow-sources:end -->
'''
    p=ROOT.parent/'sources.md';old=p.read_text()
    if '<!-- roadshow-sources:start -->' in old:
        new=re.sub(r'<!-- roadshow-sources:start -->.*?<!-- roadshow-sources:end -->',lambda m:text.strip(),old,flags=re.S)
    else:new=old.rstrip()+'\n\n'+text
    if old!=new:p.write_text(new)


def reorganize(head, chapters):
    """从概念、建模、语言到研究应用；保留原交互和逐字运行输出。"""
    refs=chapters['references']
    persist_sources(refs,''.join(chapters.values()))
    tail=refs[refs.index('</main>'):]
    renumber={'01':'01','02':'03','03':'02','04':'06','05':'06','06':'02',
              '07':'06','08':'04','09':'05','10':'07','11':'07'}
    def numbers(m):
        return '第 '+re.sub(r'\d{2}',lambda n:renumber.get(n[0],n[0]),m[1].strip())+' 章'
    chapters={k:re.sub(r'第\s*([\d、 /]+)\s*章',numbers,v) for k,v in chapters.items()}
    old_intro=chapters['what']
    operations=old_intro.split('<h3>本体、知识图谱、操作化应用怎样配合</h3>',1)[1]
    operations,database=operations.split('<h3>与数据库比较：看职责，不按产品贴标签</h3>',1)
    database=database.split('<div class="callout"><b class="h">另一种常见讲法',1)[0]
    # 名称、模型和实例先展示，再按七步解释它们如何形成。
    methods,time_part=body_only(chapters['pit']).split('<h3>展开第五步：时间口径为什么必须先设计</h3>',1)
    methods=re.sub(r'<p class="evidence">以下时点处理表.*?</p>','',methods,flags=re.S)
    methods=methods.replace('<h3>','<h4>').replace('</h3>','</h4>')
    graph=factor_graph_content()
    graph=graph.replace('<h3>先看来源，再看落地状态</h3>','<h3>模型全景：概念之间怎样连接</h3>')
    build_model='''<span id="fibo"></span><p>本章沿用第一章的因子模型：先展开同一组对象的关系，再介绍 FIBO，最后说明它们怎样一步步构建出来。</p>
<p class="model-note"><b>术语说明：</b>本例参考 Barra 模型，用 Descriptor 表示构成风格因子的“基础指标”（也称细分指标）。例如动量风格因子可包含 RSTR 与 HALPHA。它不是所有量化研究都通用的叫法；代码保留 Descriptor，正文按“基础指标”理解即可。</p>'''
    build_model+=graph+fibo_brief()+'<span id="pit"></span><h3>按七步迭代：从研究问题到可验证的模型</h3>'+methods
    c2=chapter('graph',2,'量化本体怎样构建','先界定问题，再复用术语、建立类型与规则，录入实例后用问题检验模型。',build_model)
    c3=chapter('language',3,'OWL：本体怎样表达与推理','同一套事实，用 RDF 连接，用 RDFS / OWL 解释，用 SHACL 检查显式数据。',body_only(chapters['language']))
    time_part='<p>前面通过 RSTR_JY 记录了配置与结果表的可知时间。现在把同样的版本管理思路扩展到财报：指标定义保持不变，输入事实可能在后来被更正，因此必须区分当时可知的版本。</p><h3>时间口径为什么必须先设计</h3>'+time_part
    time_part=time_part.replace('上面 Event 定义里有三个时间字段，这是本体建模对回测最直接的帮助：','事件与关系都需要记录时间。对回测尤其重要的是：')
    time_part=time_part.replace('传导类策略的前视偏差大多出在这里。','忽略关系的时间会给传导类策略带来前视偏差。')
    time_part='<p class="model-note">以下表格采用本例的回测设计口径。实际交易日历、盘中执行时刻及数据接收延迟仍需记录。</p>'+time_part
    c4=chapter('time',4,'时间口径：当时能知道什么','事实可以修订，但后来的修订不能进入过去的研究决策。',time_part)
    cases='<p>案例 A 继续计算前面 RSTR_JY 与 RSTR_TS 的结果差异。案例 B、C 再把相同的建模方法扩展到卖方消息和财报版本，分别说明证据与时间问题。</p>'+body_only(chapters['cases']).replace('保留主稿的七个案例','其他事件研究场景（展开查看）').replace('主稿案例','事件案例').replace('七个案例的共同模式','事件研究的共同模式')
    c5=chapter('cases',5,'应用案例：因子、消息与财报','把口径、证据和时间对齐，才能解释结果差异；本体本身不保证投资收益。',cases)
    # 概念分工与操作化能力移到实例之后，第一章不提前铺开工程构件。
    layers=body_only(chapters['layers']).replace('<h3>如何理解这三个观察角度</h3>','<h3>语义、操作与动态应用</h3>')
    blocks=body_only(chapters['blocks'])
    events=body_only(chapters['events'])
    c6=chapter('operations',6,'从研究模型到业务操作','计算、受控操作与审计接到模型上，才能组成可执行的研究流程。',
        '<h3>本体、知识图谱与应用怎样配合</h3>'+operations+'<span id="layers"></span>'+layers+'<span id="blocks"></span>'+blocks+'<span id="events"></span>'+events)
    c7=chapter('build',7,'本地实现与应用边界','本体语言负责语义，数据库与程序负责时点和数值计算；两者通过同一套标识连接。',
        '<h3>本体与数据库怎样分工</h3>'+database+body_only(chapters['build'])+'<span id="limits"></span>'+body_only(chapters['limits']))
    head=re.sub(r'<p class="lede">.*?</p>','<p class="lede">以量化研究中的因子、财报和事件为例，介绍本体如何组织概念、关系与规则，以及它在研究与决策中的作用。</p>',head,flags=re.S)
    head=head.replace('教学数据说明','示例数据说明')
    head=re.sub(r'<p data-track-only="[^"]+">阅读路径：.*?</p>','',head,flags=re.S)
    head=re.sub(r'<div class="content-kinds">.*?</div>','',head,flags=re.S)
    head=re.sub(r'<p class="source-note">.*?</p>','',head,flags=re.S)
    body=head+compact_first_chapter()+c2+c3+c4+c5+c6+c7+'<div class="foot"><p>示例数据与图解用于说明建模方法，程序输出不代表策略业绩。本材料不构成投资建议。</p></div>'+tail
    # 来源从页面移出，原始运行输出逐字保护。
    saved=[]
    def save(m):
        saved.append(m[0]);return f'@@PRESERVED_OUTPUT_{len(saved)-1}@@'
    body=re.sub(r'<pre class="demo-output".*?</pre>',save,body,flags=re.S)
    body=re.sub(r'<p class="evidence">(?:(?!</p>).)*<a\b.*?</p>','',body,flags=re.S)
    body=re.sub(r'<a href="#references">.*?</a>','',body,flags=re.S)
    body=re.sub(r'<p>这些继承关系是本例的建模决定.*?</p>','<p>这些继承关系是本例的建模决定，不代表 FIBO 官方认可了一整套量化模型。</p>',body,flags=re.S)
    body=re.sub(r'<a href="(?:https?://|reference/)[^"]*">(.*?)</a>',r'\1',body,flags=re.S)
    body=body.replace('class="evidence"','class="model-note"')
    replacements={
        'CNE6 第 3 页确认两个大类归属，第 13、18 页解释描述子。':'本例采用模型中的大类、风格因子与基础指标层次。',
        '（国泰君安报告也使用）':'',
        '来源：用户提供 CNE6 第 13、17、18 页。':'',
        '原数见公司 2024 年报第 13 页，更正数见公告第 6 页。。':'',
        '原数见公司 2024 年报第 13 页，更正数见公告第 6 页。':'',
        '公司 2025 年报第 9 页另列':'公司后续年报另列',
        '第 3、6 页分别列出':'分别列出',
        'Ball &amp; Brown (1968)、Bernard &amp; Thomas (1989) 是盈余信息与公告后价格反应的经典研究。':'盈余信息与公告后的价格反应是事件研究的常见主题。',
        'Cohen &amp; Frazzini (2008)':'有关经济关联的经典研究',
        'Cohen &amp; Frazzini (2008, <i>Journal of Finance</i>, “Economic Links and Predictable Returns”) 在其研究样本中发现经济关联企业间的收益可预测性，并检验投资者注意力约束的解释。该研究不能直接证明本例的 A 股策略有效。这种跨公司传导正好需要“关系”作为一等公民的数据结构。':'一个公司的经营变化，可能影响客户或供应商。研究这种传导，需要把经济关联及其有效期明确保存；影响的方向、强度和持续时间仍需用样本检验。',
        'Google 在 2012 年发布 Knowledge Graph 时使用 “Things, not strings”；DBpedia 同时提供本体及按它组织的数据。Palantir 官方则把对象、属性、链接与操作、函数等一起用于业务执行。本文借用这个操作化思路设计金融教学模型。':'知识图谱把对象和事实连接成网络；操作化应用在其上组合对象查询、计算函数与受控操作。本文参考 Palantir 的操作化思路，说明这些构件如何用于金融研究。',
        'Google 2012 · “Things, not strings”':'实体与关系组成事实网络',
        '视频的七步是本次模型的依赖顺序：':'本例采用七步迭代构建方法：',
        '本次问题最初来自 plan.md 的三个新案例；下面将它们显式编号，逐项对应到当前文件。':'围绕因子口径、卖方信息与财报版本，将研究需求列成可由模型回答的问题。',
        '保留主稿里的应用对象':'应用蓝图中的对象',
        '保留主稿的类型蓝图':'应用类型蓝图',
        '日期事实见本例的指数编制方案与 S&P 官方公告链接；':'日期以具体指数公告为准；',
        'OWL 表达能力的限制依据 W3C 子语言规范。':'',
        '为保留主稿的讲解顺序，本稿把':'本文把',
        '左侧沿用主稿的操作化建模术语':'左侧使用操作化建模术语',
        '事件研究函数示意：原稿如何组织接口':'事件研究函数示意：统一接口',
        '这一段保留主稿的函数示意':'这一段展示函数接口的设计',
        '（主稿案例 2）':'（供应链事件）',
        '（事件案例 2）':'（供应链事件）',
        '；图中个体和配置为教学设计，推断结论由输出文件核对':'',
    }
    for old,new in replacements.items():body=body.replace(old,new)
    # 图号按实际出现顺序统一；代码中对 CAR 图的指代也一并更新。
    figure_numbers={};figure_count=0
    def caption_number(m):
        nonlocal figure_count
        figure_count+=1;figure_numbers[m[2]]=str(figure_count)
        return m[1]+f'图 {figure_count}　'
    body=re.sub(r'(<div class="cap">)图 (\d+)　',caption_number,body)
    body=re.sub(r'图 (\d+) 那样的曲线',lambda m:'图 '+figure_numbers.get(m[1],m[1])+' 那样的曲线',body)
    for i,text in enumerate(saved):body=body.replace(f'@@PRESERVED_OUTPUT_{i}@@',text)
    return body
