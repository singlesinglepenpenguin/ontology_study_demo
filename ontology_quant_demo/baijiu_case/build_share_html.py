#!/usr/bin/env python3
"""生成《投研本体入门_分享版.html》。原讲义只读不改；图表、沙盘从原文按行复用；白酒案例读取本地真实运行结果。"""
import html, json, re, sys, pathlib

BASE = pathlib.Path('/Users/xiaohanbin/Desktop/code/palantir')
SRC = BASE / '投研本体入门.html'
DST = BASE / '投研本体入门_分享版.html'
DEMO = BASE / 'ontology_quant_demo'
L = SRC.read_text(encoding='utf-8').split('\n')
RUN = json.loads((DEMO / 'outputs/baijiu_case_run.json').read_text(encoding='utf-8'))
ONTO = json.loads((DEMO / 'baijiu_case/ontology.json').read_text(encoding='utf-8'))
sys.path.insert(0, str(DEMO))
from baijiu_case import runtime as RT  # noqa: E402

def seg(a, b):
    return '\n'.join(L[a - 1:b])

REF = {'1': '引言', '2': '01 节', '3': '02 节', '4': '03 节', '5': '附录', '6': '附录 A', '7': '附录 B',
       '8': '04 节', '9': '附录 C', '10': '附录 D', '11': '附录 F'}
def fix(s, strip_remember=False):
    s = re.sub(r'第 (\d+) 站', lambda m: REF.get(m.group(1), m.group(0)), s)
    if strip_remember:
        s = re.sub(r'<p class="remember">.*?</p>\n?', '', s, flags=re.S)
    return s

def expect(n, text):
    if text not in L[n - 1]:
        sys.exit(f'第 {n} 行不是预期内容：{text!r}')
for n, t in [(321, ''), (375, '<div class="tbl"'), (386, 'tklegend'), (412, '<figure'), (423, '</figure>'),
             (439, '<figure'), (443, '</figure>'), (444, 'plbox'), (464, '金融业的现状'), (469, 'sandfig'), (487, '</figure>'),
             (519, '<figure'), (532, '</tbody></table></div>'), (536, '有了地图'), (606, 'remember'),
             (610, '<div class="tbl"'), (616, '</tbody></table></div>'), (617, '<figure'), (624, '</figure>'),
             (649, '<h3>证据支持什么'), (686, '合规方面'), (696, '<figure'), (700, '</figure>'),
             (767, '<figure'), (776, '</figure>'), (778, '<figure'), (782, '</figure>'),
             (845, '手工画地图'), (886, 'remember'), (889, '起点是四张普通的表'), (914, '</ol>'), (916, '<h3>风险和常见的坑'),
             (1028, '<h3>全文一张表'), (1091, 'class="foot"'), (1097, '<script>'), (1202, '第 5 站投资地图'),
             (1247, '图表提示'), (1282, '</script>')]:
    if t: expect(n, t)

def pre(text, cls=''):
    return f'<pre{cls}><code>{html.escape(text, quote=False)}</code></pre>'

def sub1(s, old, new):
    if old not in s:
        sys.exit('未找到：' + old[:60])
    return s.replace(old, new)

# ---------------- 样式 ----------------
head = seg(1, 321) + r'''
/* 分享版：投屏排版，正文加宽，目录固定在左侧 */
body{font-size:17px}
.wrap{grid-template-columns:272px minmax(0,1fr);gap:56px;max-width:1640px;padding-inline:40px}
nav.toc{font-size:15px;top:28px;max-height:calc(100vh - 56px);padding-right:8px;border-right:1px solid var(--line)}
nav.toc .brand{font-size:21px;margin-bottom:6px}
nav.toc .sub{font-size:12.5px;color:var(--muted);margin:0 0 18px;line-height:1.5}
nav.toc li{padding-left:24px}
nav.toc a{padding:7px 10px;line-height:1.45;display:flex;gap:10px;align-items:baseline}
nav.toc li::before{top:13px}
nav.toc .tn{font:600 12px var(--f-mono);color:var(--obj);min-width:2.6em;flex:none}
main{max-width:1000px}
p,li,.remember,.oneline dd,.ans dd,.qa dd{max-width:none}
h2{font-size:30px}
h3{font-size:20px}
.lede{font-size:18.5px;max-width:none}
table{font-size:14.6px}
.fig .cap{font-size:13.5px}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:10px 0 16px}
.three>div{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 16px;font-size:15px;line-height:1.7;min-width:0}
.three b{display:block;font-size:16px;margin-bottom:2px}
.rung{display:block;background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--obj);border-radius:12px;padding:18px 22px;margin:16px 0}
.rung.t2{border-left-color:var(--link)} .rung.t3{border-left-color:var(--act)}
.rung .k{font:600 12px var(--f-mono);letter-spacing:.06em;color:var(--muted)}
.rung h4{font-size:19px;margin:2px 0 10px}
.rung dl{margin:0 0 14px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 28px}
.rung dt{font:600 12.5px var(--f-body);color:var(--muted)}
.rung dd{margin:0;font-size:15.5px;line-height:1.7}
.rung .code{min-width:0}
.rung .code .lb{font:600 12px var(--f-body);color:var(--muted);display:block;margin:0 0 4px}
.rung pre,.pre2 pre,main pre{white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word}
.rung pre{font-size:13.5px;margin:0 0 14px}
nav.toc{font-size:16px}
.qa{margin:12px 0 0;border-top:1px solid var(--line)}
.qa>div{padding:12px 0;border-bottom:1px solid var(--line)}
.qa dt{font-weight:700;margin-bottom:3px}
.qa dd{margin:0}
.pre2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:10px 0 6px}
.pre2>div{min-width:0}
.pre2 .lb{font:600 12.5px var(--f-body);color:var(--muted);display:block;margin-bottom:4px}
.pre2 pre{margin:0;font-size:13px}
.vs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:12px 0 18px}
.vs>div{border:1px solid var(--line);border-radius:10px;padding:14px 18px;background:var(--surface);min-width:0;font-size:15.5px;line-height:1.75}
.vs>div.ok{border-color:var(--act);background:var(--act-soft)}
.vs>div.bad{border-color:var(--risk);background:var(--risk-soft)}
.vs b.h{display:block;margin-bottom:4px}
.steps4{counter-reset:s}
details.appx{margin:12px 0 0;border:1px solid var(--line);border-radius:10px;background:var(--surface);padding:12px 18px}
details.appx>summary{cursor:pointer;font:700 17px/1.5 var(--f-body)}
details.appx[open]>summary{margin-bottom:6px}
details.appx h3:first-of-type{margin-top:14px}
@media (max-width:1180px){.rung dl,.pre2,.vs{grid-template-columns:minmax(0,1fr)}.wrap{gap:36px;padding-inline:24px;grid-template-columns:232px minmax(0,1fr)}}
@media (max-width:900px){.three{grid-template-columns:minmax(0,1fr)}.wrap{grid-template-columns:minmax(0,1fr);padding-inline:16px}nav.toc{border-right:0}nav.toc .sub{display:none}}
</style>'''

TOC_ITEMS = [('why', '引言', 'AI 为何难以进入生产'), ('what', '01', '本体的定义与要素'), ('op', '02', '从语义到行动'),
             ('pit', '03', '时点一致性与前视偏差'), ('demo', '04', '案例实测：白酒股取数'), ('land', '05', '本体怎么落地'),
             ('end', '结语', '三句话总结'), ('qa', 'FAQ', '常见问题'), ('appendix', '附录', '延伸材料')]
TOC = ('<div class="wrap">\n<nav class="toc" aria-label="目录">\n  <div class="brand">投研本体入门</div>\n'
       '  <p class="sub">让 AI 按业务规则工作</p>\n  <ol>\n'
       + '\n'.join(f'    <li><a href="#{i}"><span class="tn">{n}</span><span>{t}</span></a></li>' for i, n, t in TOC_ITEMS)
       + '\n  </ol>\n  <button class="themebtn" id="themeBtn" type="button">切换深/浅色</button>\n</nav>\n')

def h2(i, title=None):
    n, t = next((n, t) for j, n, t in TOC_ITEMS if j == i)
    return f'<h2 id="{i}"><span class="n">{n}</span>{title or t}</h2>'

HERO = '''<main>
<header class="hero">
  <div class="eyebrow">投研本体入门</div>
  <h1>本体：让 AI 按<em>业务规则</em>工作</h1>
  <p class="lede">AI 让个人效率提升很多，放进团队和公司的生产流程却常常用不起来。一个主要原因是它不认识具体的业务：哪个代码对应哪家公司，净利润按什么口径取，某条信息当时是否已经公开，谁有权修改什么。本体是一种方法，把这些写成 AI 和程序都能读的定义。</p>
</header>
<dl class="oneline">
  <div><dt>本体是什么</dt><dd>一张业务地图：有什么东西、怎么连、用什么口径、守什么规矩，写成程序能读的形式。</dd></div>
  <div><dt>量化里解决什么</dt><dd>最典型的是时点。每条事实都带时间，人做回测和 Agent 复盘都只能看到当时已经公开的信息。</dd></div>
  <div><dt>怎么落地</dt><dd>它是方法，不是要采购的产品。从团队常问的问题出发，拆出对象、关系和口径，对上现有数据，再用问题集验收。</dd></div>
</dl>
<p class="guide">文中标记：<span class="ev ev-w">厂商自述</span> 数字来自有商业利益的一方；<span class="ev ev-w">作者自测</span> 作者自己跑的实测；<span class="ev ev-m">预印本</span> 论文尚未经同行评审；<span class="ev ev-i">本文判断</span> 是我们的看法，不是引用。事实核实截至 2026 年 11 月。</p>
'''

WHY = '\n' + h2('why') + '''
<p>过去一年，研究员用 AI 写代码、读研报、整理纪要，个人效率提升很明显。放到团队和公司层面，提升往往不大。不少公司已经开始压缩 AI 预算，因为投入之后，整体效率没有明显变化。</p>
<p>原因之一是：AI 很聪明，但不认识具体的业务。问它“苹果今天涨了多少”，它大多数时候回答苹果公司的股价，偶尔回答苹果期货，甚至 iPhone 的价格。到了投研场景，这类问题更多：</p>
<ul>
<li>茅台、贵州茅台、600519、600519.SH 是不是同一个东西？有 A 股和 H 股的公司要不要分开？</li>
<li>“净利润”指归母还是含少数股东损益？单季还是累计？首次披露的版本还是后来修订的版本？</li>
<li>回测 2023 年，能不能用 2024 年才披露的供应商关系？</li>
</ul>
<p>这些规矩资深研究员心里有数，但一般没有写成程序能读的规则。AI 不知道这些规矩，就容易按推测作答。</p>
<h3>Palantir 做对了什么</h3>
<p>本体这个词近来被频繁提起，很大程度上是因为 Palantir。它的核心产品叫 <a class="pl" href="https://www.palantir.com/platforms/ontology/" target="_blank" rel="noopener">Ontology</a>。在大模型出现以前，它已经为政府、国防和企业客户做了一件事：把业务写成<b>对象、关系和动作</b>。比如有哪些设备，分别属于哪个单位，谁有权调度，调度以后要记录什么。大模型出现以后，Agent 可以按这套定义工作，比较快地接入客户的真实流程。</p>
<p>因此，这里所说的本体<b>不是某个软件功能，而是一种方法</b>：先把业务写清楚，再让 AI 进来工作。具体写成什么形式，取决于业务规模，见 05 节。</p>
<p class="remember"><span>要点</span>AI 难以进入生产，很多时候是因为它不知道业务规则。本体就是把规则写下来。</p>
'''

WHAT = '\n' + h2('what', '本体的定义与要素：一张人和机器共用的业务地图') + '''
<h3>从一个问题说起</h3>
<p>早上传来消息：一家手机大厂要砍单三成。基金经理问：组合里谁受影响？</p>
<p>资深研究员几分钟就能回答：这家手机厂有哪几家核心供应商，谁的收入最依赖它，组合里持有哪几只。新人要翻年报里的前五大客户，搜研报，再和持仓表一只只对，一下午过去了，还可能漏掉一家。两个人看到的数据一样，差别是资深研究员脑子里有一张<b>地图</b>。新人卡住的地方可以归成两类：</p>
<div class="tbl" style="--tmin:600px"><table>
<thead><tr><th>问题</th><th>具体是什么</th><th>后果</th></tr></thead>
<tbody>
<tr><td class="nw"><b>东西没连起来</b></td><td>客户关系在年报里，持仓在组合系统里，公告在另一个库里。每个系统都没错，但没有一处写着“乙声学向甲手机供货，占乙收入 40%”。</td><td>每次都要人工重新拼，拼得好不好取决于谁来拼。</td></tr>
<tr><td class="nw"><b>含义没写下来</b></td><td>同一个东西有多种写法：茅台、600519.SH。同一个词有多种口径，比如净利润可以是归母或合并、单季或累计、首版或修订版。</td><td>几个人取同一个数，结果都不一样。查询都能跑通，也没人报错。</td></tr>
</tbody></table></div>
<p>本体要做的就是这两件事：<b>把东西连起来，把含义写下来，并且写成程序也能读的形式。</b></p>
<h3>地图上有五种东西</h3>
''' + fix(seg(375, 386)) + '''
<p>五个词的含义：有什么东西（类），具体是哪一个（个体），身上有什么信息（属性），和谁相连（关系），哪些写法合法（规则）。</p>
<h3>它和数据字典、知识图谱有什么区别</h3>
<div class="tbl" style="--tmin:680px"><table>
<thead><tr><th>词</th><th>写给谁</th><th>回答什么</th><th>例子</th></tr></thead>
<tbody>
<tr><td class="nw">数据库</td><td class="nw">程序</td><td>存了哪些数字</td><td>聚源的利润表</td></tr>
<tr><td class="nw">数据字典</td><td class="nw">人</td><td>这个字段什么意思</td><td><code>NPParentCompanyOwners</code> 是归母净利润</td></tr>
<tr><td class="nw">语义层</td><td class="nw">程序</td><td>这个指标怎么算</td><td>归母净利润取合并报表、累计口径，按披露日取版本</td></tr>
<tr class="hl"><td class="nw">本体</td><td class="nw">人和程序</td><td>有什么、怎么连、守什么规矩</td><td>包含上面这些，另外写明“公司发行证券”“供应关系两端必须是公司”</td></tr>
<tr><td class="nw">知识图谱</td><td class="nw">人和程序</td><td>具体有哪些事实</td><td>“乙声学供应给甲手机，2022 年 4 月披露”</td></tr>
</tbody></table></div>
<p>简单区分：数据字典是写给人看的说明；本体是写给程序用的规则，比数据字典多了关系和约束；知识图谱是按本体填进去的具体事实。本体像地图的图例，知识图谱像按图例画好的地图。这些用普通数据库和代码也能实现，本体的价值不在新名字，而在于<b>规矩只写一次，所有人、所有程序共用</b>。</p>
<h3>金融业已有的公共本体：FIBO</h3>
<p>2008 年金融危机时，监管发现各家机构对同一种合同、同一个交易对手叫法不同，风险数据汇总不起来。后来行业一起编了一套共同定义，叫 FIBO（金融业务本体），免费公开。看它怎么定义普通股：</p>
''' + fix(seg(412, 423)) + '''
<p>它的好处是继承。上层规定了金融工具要有发行人和计价货币，下层的普通股就不用重复写。投研团队可以把 FIBO 当参考书，给概念下定义时查一查。它不含 A 股数据，也不需要整套搬进自己的系统。</p>
<h3>写下来以后，程序能多做什么</h3>
<div class="three">
<div><b>查错</b>如果抽取时把“研发部”填成供应商，规则会直接报错，不用等到回测才发现。</div>
<div><b>推理</b>甲控股乙、乙控股丙，可以推出甲间接控制丙。这条事实不需要人手写。</div>
<div><b>顺着关系查</b>从手机厂出发，走一步是供应商，走两步是供应商的供应商，再和持仓对上。03 节的例子就是这样查的。</div>
</div>
<details class="tech"><summary>学术定义</summary>
<p>常引用的是 <a href="https://doi.org/10.1006/knac.1993.1008" target="_blank" rel="noopener">Gruber（1993）</a>和 <a href="https://doi.org/10.1016/S0169-023X%2897%2900056-6" target="_blank" rel="noopener">Studer 等（1998）</a>：本体是“对共享概念化的形式化、明确的规范说明”。拆开是四个要求：挑出重要的概念（概念化）；写明白（明确）；机器能读（形式化），一份 Word 文档不算；团队认可（共享），不是某个系统的私有约定。</p>
</details>
<p class="remember"><span>要点</span>本体写的是有什么、怎么连、用什么口径、守什么规矩，而且写成程序能读的形式。</p>
'''

OP = '\n' + h2('op', '从语义到行动：Palantir 的操作化本体') + '''
<p>前面讲的都是<b>名词</b>，也就是业务里有什么。只有名词时，AI 能查、能回答，但还不能操作。Palantir 多做了一步，把<b>动词</b>也写进本体：能做什么操作，谁能做，做完以后记下什么。</p>
<div class="tbl" style="--tmin:600px"><table>
<thead><tr><th>层</th><th>回答什么</th><th>投研例子</th></tr></thead>
<tbody>
<tr><td class="nw">语义层（名词）</td><td>有什么</td><td>公司、证券、因子、事件，以及它们之间的关系</td></tr>
<tr class="hl"><td class="nw">动能层（动词）</td><td>能做什么，谁能做，做完怎么记</td><td>研究员提交因子入库，组合经理批准后才能进模型；Agent 只能提议，不能批准</td></tr>
<tr><td class="nw">动态层（推演）</td><td>如果这样做会怎样</td><td>假设某家供应商停产，组合暴露会变化多少</td></tr>
</tbody></table></div>
<h3>动能层举例：把“因子入库”写成一个操作</h3>
<p>新因子在研究员手里时，只是一个研究结果。<b>入库</b>指它进入团队正式使用的多因子模型，开始影响真实组合的选股和权重。<b>组合经理</b>对组合的业绩和风险负责，所以因子能不能进模型，由组合经理决定。</p>
<p>在本体里，“因子入库”是一个事先定义好的操作，每一步都有规定：</p>
<div class="tbl" style="--tmin:600px"><table>
<thead><tr><th>环节</th><th>规定</th><th>由谁执行</th></tr></thead>
<tbody>
<tr><td class="nw">发起</td><td>研究员，或替研究员工作的 Agent，提交入库申请</td><td class="nw"><span class="who who-man">研究员</span> <span class="who who-llm">Agent</span></td></tr>
<tr><td class="nw">提交检查</td><td>必须附回测报告；回测使用时点数据；样本外表现达标。缺一项，申请提交不了</td><td class="nw"><span class="who who-code">程序检查</span></td></tr>
<tr class="hl"><td class="nw">批准</td><td>只有组合经理能批准或否决，研究员和 Agent 都没有这个权限</td><td class="nw"><span class="who who-man">组合经理</span></td></tr>
<tr><td class="nw">状态变化</td><td>批准后，因子状态从“研究中”变为“已上线”，下一次组合计算开始使用</td><td class="nw"><span class="who who-code">程序执行</span></td></tr>
<tr><td class="nw">留痕</td><td>记录谁提交、依据哪份报告、谁批准或否决、什么时间</td><td class="nw"><span class="who who-code">程序记录</span></td></tr>
</tbody></table></div>
<p>有了这份记录，半年以后就能复盘：哪些被否决的因子，后来证明是有效的？很多团队缺的正是这份决策记录。对 Agent 来说，动能层也划定了权限边界：它能提交申请，不能批准；没有写进本体的操作，它做不了。</p>
<h3>动态层举例：假设一家供应商停产</h3>
<p>动态层回答“如果这样做会怎样”，做法是在数据副本上推演。语义层已经记着这家供应商给谁供货、占多少，组合持有哪些公司；在副本上假设它停产，程序沿着供应关系找出受影响的下游公司，再对上持仓，算出组合暴露有多大。</p>
<p>推演不改真实数据。看完结果如果要减仓，仍然通过动能层提交、由有权限的人批准。</p>
<p class="guide" style="margin-bottom:14px">三层的说法来自 Palantir <a class="pl" href="https://www.palantir.com/platforms/foundry/" target="_blank" rel="noopener">产品页</a>的 “semantic, kinetic, and dynamic elements”。官方文档详细讲的是前两层；把动态层理解为情景推演，是本文的解读 <span class="ev ev-i">本文判断</span>。</p>
''' + fix(seg(439, 443)) + '''
<p class="remember"><span>要点</span>名词告诉 AI 业务里有什么。动词规定 AI 能做什么，做完留下什么记录。</p>
'''

KDX = sub1(fix(seg(778, 782)), 'Agent 用两个日期分别取数，得到图上两个点', '按两个观察日分别取数，得到图上两个点')
PIT = '\n' + h2('pit') + '''
<p>本体对量化研究最直接的价值是<b>时点</b>，英文叫 point-in-time，简称 PIT。量化研究里很常见、也很隐蔽的一个错误叫<b>前视偏差</b>：做历史研究时，用了那个时点还不知道的信息。</p>
<p>回到前文的砍单问题。下面是一个虚构的小世界：先选一个决策日期，看组合里谁受影响；再切到“今天的地图”，看结果怎么变。</p>
''' + fix(seg(469, 487)) + '''
<h3>这个例子说明什么</h3>
<p>站在 2023 年底，用当时已经披露的关系，受影响的是乙声学和己光学，持仓合计 9%。日期不变，只把地图换成今天的版本，结果变成 15%。错误同时出现在两个方向：</p>
<ul>
<li><b>多算：</b>丙结构件和丁材料的供货关系 2024 年才披露，2023 年底的人还不知道。</li>
<li><b>漏算：</b>己光学 2024 年 4 月停止供货，今天的地图里已经没有它；可是在 2023 年底，它确实还是供应商。</li>
</ul>
<p>多算会让回测看起来比实盘准，漏算会让当时真实存在的风险被漏掉。这两种错误都不会触发报错，算出来的数字也很精确。另外，9% 和 15% 是受影响股票在组合里的权重合计，不代表组合会跌这么多。</p>
<p>本体的解决办法不靠研究员每次提醒自己，而是把时间写进结构里：<b>每条关系都记录生效、失效和披露日期；每次取数都要说明“站在哪一天看”；程序只返回那一天以前已经披露的事实。</b>本体规定“事实必须带时间”，运行层负责执行这条规定。这样，人写的回测和 Agent 跑的复盘遵守同一套规则。</p>
<h3>不只是关系，所有事实都有时间</h3>
<p>一条消息至少有四个时间：现实发生、公告发布、系统拿到、最早可以交易。如果把晚上才发布的公告算到当天收盘价上，回测收益就会被高估。</p>
''' + fix(seg(519, 532)) + '''
<p>财报修订是最容易被忽视的一类。康得新 2017 年的归母净利润，当年看是正 24.74 亿元，今天看是负 24.60 亿元：</p>
''' + KDX + '''
<p>两个数都曾是当时能看到的官方数据。回测时用今天的数字，等于提前知道了这次财务更正。在聚源的 10.9 万个公司年报期里，首版到末版改动超过 1% 的约占 10.4% <span class="ev ev-w">作者自测</span>。</p>
<h3>AI 时代这件事更严重：模型自己记得未来</h3>
<p>用大模型做历史复盘，还有一层新的泄漏：模型训练时已经读过后来发生的事。下面这项研究要求模型“忽略 2010 年之后的信息”，它的准确率仍然有 98%。准确率直到模型真实的知识截止日之后才下降。</p>
''' + fix(seg(617, 624)) + '''
<p>所以，“请你站在 2023 年回答”这类提示并不可靠。更可靠的做法是：先由程序按日期过滤数据，再交给模型。模型负责理解问题和组织回答，不靠它自己的记忆提供历史事实。检验 AI 参与的策略时，要使用模型知识截止日以后的样本。</p>
<p class="remember"><span>要点</span>回测要用当年的地图。时间规则要写进定义，由程序执行，不能指望人或模型自己记得遵守。</p>
'''

# ---------------- 04 白酒案例：全部数据来自本地真实运行 ----------------
V = RUN['variants']['rows']
assert abs(V[0]['total'] - 769.37) < 1e-6
main_calls = RUN['with_ontology']['calls']
gm = next(c for c in main_calls if c['tool'] == 'get_metric')['result']
sc = next(c for c in main_calls if c['tool'] == 'screen_companies')['result']
agent_runs = [RUN['with_ontology']] + RUN['with_ontology_repeats']
agent_ok = all(len(next(c for c in r['calls'] if c['tool'] == 'screen_companies')['result']['companies']) == 8
               and next(c for c in r['calls'] if c['tool'] == 'get_metric' and c['args']['metric'] == 'net_profit_parent')['result']['total'] == 769.37
               for r in agent_runs)
assert agent_ok and len(agent_runs) == 4

asof_set = set(RUN['variants']['as_of_companies'])
NAMES = ['贵州茅台', '五粮液', '泸州老窖', '洋河股份', '山西汾酒', '古井贡酒', '今世缘', '顺鑫农业', '口子窖', '水井坊', '迎驾贡酒', '酒鬼酒', '舍得酒业']
def parse_memory(ans):
    names = [n for n in NAMES if re.search(r'\|\s*' + n + r'\s*\|', ans)]
    tot = re.search(r'合计[^0-9]{0,20}?([0-9][0-9,]*\.[0-9]+)', ans).group(1)
    return names, tot
mem_runs = [RUN['without_ontology']] + RUN['without_ontology_repeats']
mem_rows = []
for i, r in enumerate(mem_runs, 1):
    names, tot = parse_memory(r['answer'])
    extra = [n for n in names if n not in asof_set]
    ok = not extra and set(names) == asof_set
    mem_rows.append(f'<tr><td class="nw">第 {i} 次</td><td class="num">{len(names)} 家</td><td class="num">{tot}</td>'
                    f'<td>{"、".join(extra) if extra else "无"}</td><td><span class="st {"st-good" if ok else "st-bad"}">{"名单正确" if ok else "名单错误"}</span></td></tr>')

detail_rows = ''.join(f'<tr><td class="nw">{r["code"]}</td><td class="nw">{r["name"]}</td><td class="num">{r["value"]:.2f}</td><td class="nw">{r["published"]}</td><td>{r["version"]}</td></tr>'
                      for r in sorted(gm['rows'], key=lambda r: -r['value']))

rel_json = json.dumps(ONTO['relations'], ensure_ascii=False, indent=2)
metric_json = json.dumps({'net_profit_parent': ONTO['metrics']['net_profit_parent']}, ensure_ascii=False, indent=2)
rules_json = json.dumps({'rules': ONTO['rules']}, ensure_ascii=False, indent=2)

FIVE = fix(seg(767, 776))
FIVE = FIVE.replace('net_profit 字段', 'NetProfit 字段')
FIVE = sub1(FIVE, '<small>漏了顺鑫农业</small>', '<small>漏了顺鑫农业，汾酒取了调整版</small>')
FIVE = sub1(FIVE, '漏了顺鑫农业，还混入事后调整', '漏了顺鑫农业（2021-12-13 调出）；山西汾酒取了次年调整后的 19.69，首次披露为 19.39')
FIVE = re.sub(r'<p class="cap">.*?</p>', '<p class="cap">单位亿元。数据：聚源，2021-01-04 沪深300成分中的 8 家白酒公司 2019 年报，本地复现 <span class="ev ev-w">作者自测</span>。</p>', FIVE, flags=re.S)

guard_tool = RUN['guard']['calls'][-1]['result']['not_visible'][0]['reason']
DEMO_HTML = '\n' + h2('demo') + f'''
<p>为了看清本体在实际取数中起什么作用，我们用聚源的真实 A 股数据，把一个问题完整跑了一遍：数据通过只读接口下载到本地，模型使用 DeepSeek（{RUN['model']}），每一步结果都保存了下来，可以复现 <span class="ev ev-w">作者自测</span>。</p>
<div class="q"><span>研究问题</span>{RUN['question']}</div>
<p>问题只有一句话，但包含四个要素，每一个都可能取错：</p>
<div class="tbl" style="--tmin:640px"><table>
<thead><tr><th>要素</th><th>问题里的说法</th><th>需要写明的规则</th></tr></thead>
<tbody>
<tr><td class="nw"><b>对象</b></td><td class="nw">沪深300、白酒</td><td>指数指哪一个；白酒按哪套行业分类</td></tr>
<tr><td class="nw"><b>范围</b></td><td class="nw">当时的成分</td><td>指数成分和行业归属都会变化，要取 2021-01-04 当天有效的版本</td></tr>
<tr><td class="nw"><b>指标</b></td><td class="nw">净利润</td><td>归母还是含少数股东损益；合并报表还是母公司报表</td></tr>
<tr><td class="nw"><b>时间</b></td><td class="nw">站在 2021-01-04</td><td>财报只用当天以前已经披露的版本</td></tr>
</tbody></table></div>

<h3>第一步：不接本体，直接问模型</h3>
<p>先不提供任何工具和数据，把同一个问题直接交给模型，连续问 4 次：</p>
<div class="tbl" style="--tmin:620px"><table>
<thead><tr><th>提问</th><th class="num">名单</th><th class="num">合计（亿元）</th><th>多算的公司</th><th>结果</th></tr></thead>
<tbody>{''.join(mem_rows)}</tbody></table></div>
<p>每家公司的利润，模型都记得很准，比如贵州茅台 412.06 亿元、五粮液 174.02 亿元。错在名单：后三次都多算了口子窖，其中两次还多算了水井坊、迎驾贡酒和酒鬼酒。按聚源的成分记录，前三家从未进入沪深300，水井坊 2013 年已被调出。四次回答格式都很完整，数字都精确到小数点后两位，只看答案本身，判断不出哪一次是对的。</p>
<div class="callout"><b class="h">问题出在哪里</b><p>模型不缺知识，缺的是“那一天谁在指数里”这类带时间的事实。它只能凭记忆回答，给不出来源，也无法自己核对。</p></div>

<h3>第二步：人工写查询，同样会出错</h3>
<p>换成人工直接查数据库。几种常见写法都能正常运行，也都不报错，结果却各不相同：</p>
{FIVE}
<p>第二行最难发现，与正确结果只差约 1%。它用了今天的沪深300成分，漏掉了 2021 年 12 月调出的顺鑫农业；又取了今天能看到的最新财报版本，把山西汾酒次年调整后的 19.69 亿元当成了当时的数。查询没有报错，数字也很精确，但回答的已经不是原来的问题。</p>

<h3>第三步：把规则写进本体</h3>
<p>本体要做的，是把四个要素的规则写成程序能读的定义。这个案例的本体是一个 JSON 文件，核心是三部分，下面是原文：</p>
<div class="pre2">
<div><span class="lb">关系：指数成分和行业归属都带有效期</span>{pre(rel_json)}</div>
<div><span class="lb">指标：“净利润”的口径写死</span>{pre(metric_json)}</div>
</div>
<span class="lb" style="font:600 12.5px var(--f-body);color:var(--muted)">规则：运行层逐条执行</span>
{pre(rules_json)}

<h3>第四步：Agent 通过运行层取数</h3>
<p>运行层是一段普通的 Python 程序，读取这份定义，向模型开放四个工具。模型看不到表名和字段名，只能选工具、填参数；查询怎么写、交集和加总怎么算，都由程序完成。</p>
''' + fix(seg(696, 700)) + f'''
<div class="tbl" style="--tmin:620px"><table>
<thead><tr><th>工具</th><th>作用</th><th>本体里对应的定义</th></tr></thead>
<tbody>
<tr><td class="nw"><code>resolve_entity</code></td><td>把“沪深300”“白酒”等名称换成唯一对象；有歧义时返回候选</td><td>objects</td></tr>
<tr><td class="nw"><code>describe_metric</code></td><td>查一个指标的口径</td><td>metrics</td></tr>
<tr><td class="nw"><code>screen_companies</code></td><td>按观察日取指数成分和行业归属的交集</td><td>relations 的有效期</td></tr>
<tr><td class="nw"><code>get_metric</code></td><td>按口径取数，只用观察日以前的版本，并由程序加总</td><td>metrics、rules</td></tr>
</tbody></table></div>
<p>工具清单由定义自动生成，比如 <code>get_metric</code> 的指标可选项直接来自 metrics；在定义里新增一个指标，清单自动多一项。接上本体以后，模型的实际调用过程如下：</p>
<div class="tbl" style="--tmin:720px"><table>
<thead><tr><th>步骤</th><th>模型请求</th><th>运行层返回</th></tr></thead>
<tbody>
<tr><td class="nw">1</td><td><code>resolve_entity("沪深300", 指数)</code></td><td>000300</td></tr>
<tr><td class="nw">2</td><td><code>resolve_entity("白酒", 行业)</code></td><td>白酒，申万行业分类（聚源标准 38）</td></tr>
<tr><td class="nw">3</td><td><code>describe_metric("净利润")</code></td><td>归母净利润；合并报表；年度累计；取观察日以前披露的最新一版</td></tr>
<tr><td class="nw">4</td><td><code>screen_companies("000300", "白酒", "2021-01-04")</code></td><td>当日成分 {sc['index_members']} 只，白酒 {sc['industry_members']} 只，交集 {len(sc['companies'])} 只 <span class="who who-code">程序计算</span></td></tr>
<tr><td class="nw">5</td><td><code>get_metric("net_profit_parent", 8 只, "2019-12-31", "2021-01-04")</code></td><td>8 个数值，各带披露日和版本；合计 {gm['total']:.2f} 亿元 <span class="who who-code">程序计算</span></td></tr>
</tbody></table></div>
<p>第 4、5 步，运行层按定义生成的查询条件如下（保存在审计记录里，模型看不到）：</p>
{pre('第 4 步  ' + sc['compiled'] + chr(10) + '第 5 步  ' + gm['compiled'])}
<p>最终返回的明细：</p>
<div class="tbl" style="--tmin:560px"><table>
<thead><tr><th>代码</th><th>公司</th><th class="num">2019 年归母净利润（亿元）</th><th>披露日</th><th>版本</th></tr></thead>
<tbody>{detail_rows}<tr class="hl"><td></td><td><b>合计</b></td><td class="num"><b>{gm['total']:.2f}</b></td><td colspan="2">由程序加总，8 家全部可见</td></tr></tbody></table></div>

<h3>三种方式对比</h3>
<div class="tbl" style="--tmin:720px"><table>
<thead><tr><th>方式</th><th>公司名单</th><th>合计（亿元）</th><th>能否追溯</th></tr></thead>
<tbody>
<tr><td class="nw">不接本体，直接问模型（4 次）</td><td>8、9、12、12 家</td><td>{' / '.join(parse_memory(r['answer'])[1] for r in mem_runs)}</td><td>没有来源，无法核对</td></tr>
<tr><td class="nw">人工写查询（5 种写法）</td><td>7 或 8 家</td><td>617.71 至 1,387.08</td><td>取决于写法，出错也不报错</td></tr>
<tr class="hl"><td class="nw">接入本体的 Agent（4 次）</td><td>每次 8 家</td><td>每次 769.37</td><td>每个数带披露日、版本和生成的查询</td></tr>
</tbody></table></div>
<p class="guide">4 次 Agent 运行中，有 1 次在 769.37 亿元之外，额外取了“含少数股东损益”口径（807.14 亿元）作为对照，并在回答中分列标注。</p>

<h3>时点拦截：信息还没有公开时</h3>
<p>再换一个问题：“{RUN['guard']['question']}” 贵州茅台 2019 年年报在 2020-04-22 才披露。</p>
<div class="vs">
<div class="ok"><b class="h">接入本体</b><code>get_metric</code> 返回：“{guard_tool}”。Agent 回答看不到这个数，也没有用之后的版本替代。</div>
<div class="bad"><b class="h">不接本体</b>模型称当时可参考 2020-01-02 的经营情况公告（约 405 亿元），随后又补充“后来年报最终数为 412.06 亿元”。在回测或复盘流程里，这句补充就是未来信息泄漏。</div>
</div>
<p>这个对比也显示了本案例本体的边界：它只登记了正式利润表，没有登记经营情况公告和业绩快报，所以 Agent 只能回答“看不到”。本体覆盖了哪些数据，Agent 才能使用哪些数据；要回答这类问题，需要把快报、预告作为事件登记进本体。</p>
<details class="tech"><summary>复现方式</summary>
<p>代码在 <code>ontology_quant_demo/baijiu_case/</code>：<code>ontology.json</code> 是本体定义，<code>runtime.py</code> 是运行层，<code>run_case.py</code> 运行三种方式的对比，结果写入 <code>outputs/baijiu_case_run.json</code>。数据来自聚源，只读下载到本地（{RUN['data']['fetched_at'][:10]}）。行业归属使用聚源标准 38（申万行业分类），旧版“白酒”归属在 2021-07-30 撤销、改为“白酒Ⅲ”，两者都按有效期处理。不接本体的对照只做了 4 次提问，用来说明现象，不是准确率统计。</p>
</details>
<p class="remember"><span>要点</span>模型记得数字，却记不清“当时”。把对象、范围、口径和时间写成规则，由运行层执行，同一个问题才能稳定地得到同一个可追溯的答案。</p>
'''

# ---------------- 05 落地 ----------------
JSON_FULL = json.dumps({'net_profit_parent': {
    'label': '归母净利润', 'synonyms': ['净利润', '归母净利润', '归属于母公司股东的净利润'],
    'table': 'LC_IncomeStatementAll', 'field': 'NPParentCompanyOwners',
    'statement': '合并报表（IfMerged = 1）', 'period': '年度累计；单季需另行计算',
    'version': '只取 InfoPublDate <= 观察日的最新一版', 'unit': '亿元',
    'not_applicable': [], 'owner': '金工组', 'updated': '2026-11-12'}}, ensure_ascii=False, indent=2)
HOOK = '''# hooks/inject_ontology.py：用户提问前运行，把命中的定义加入上下文
import json, sys

prompt = json.load(sys.stdin)["prompt"]
with open("ontology/metrics.json", encoding="utf-8") as f:
    metrics = json.load(f)

hits = {k: v for k, v in metrics.items()
        if any(word in prompt for word in v["synonyms"])}
if hits:
    print("取数时必须遵守以下口径定义：")
    print(json.dumps(hits, ensure_ascii=False, indent=2))'''
HOOK_CFG = json.dumps({'hooks': {'UserPromptSubmit': [{'hooks': [{'type': 'command', 'command': 'python3 hooks/inject_ontology.py'}]}]}}, ensure_ascii=False, indent=2)
TOOL_FULL = json.dumps(RT.tool_specs()[3], ensure_ascii=False, indent=2)
TTL = '''@prefix q:    <https://example.org/quant#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix corp: <https://spec.edmcouncil.org/fibo/ontology/BE/LegalEntities/CorporateBodies/> .

# 类：复用 FIBO 的上市公司定义
q:Company a owl:Class ;
    rdfs:subClassOf corp:PubliclyHeldCompany .
q:FactorImplementation a owl:Class .
q:FundamentalDescriptor a owl:Class .

# 属性：因子实现是否使用时点数据
q:implements a owl:ObjectProperty ;
    rdfs:domain q:FactorImplementation .
q:usesPIT a owl:DatatypeProperty, owl:FunctionalProperty ;
    rdfs:domain q:FactorImplementation ;
    rdfs:range  xsd:boolean .

# 推理：基本面因子实现 = 实现了某个基本面描述符的因子实现
q:FundamentalImpl owl:equivalentClass [
    a owl:Class ;
    owl:intersectionOf ( q:FactorImplementation
        [ a owl:Restriction ;
          owl:onProperty q:implements ;
          owl:someValuesFrom q:FundamentalDescriptor ] ) ] .

# 推理：时点口径实现 = 基本面因子实现 且 usesPIT 为 true
q:PITImpl owl:equivalentClass [
    a owl:Class ;
    owl:intersectionOf ( q:FundamentalImpl
        [ a owl:Restriction ;
          owl:onProperty q:usesPIT ;
          owl:hasValue true ] ) ] .'''
SHACL = '''@prefix q:   <https://example.org/quant#> .
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

# 校验：每个基本面因子实现必须写明是否使用时点数据，且只能写一次
q:FundamentalImplShape a sh:NodeShape ;
    sh:targetClass q:FundamentalImpl ;
    sh:property [
        sh:path     q:usesPIT ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:datatype xsd:boolean ] .'''

LAND = '\n' + h2('land') + f'''
<p>落地分两件事：先把本体<b>建出来</b>，再决定它<b>写成什么形式</b>、<b>怎么交给 Agent</b>。后两个是独立的选择。</p>

<h3>怎么建：五步</h3>
<div class="tbl" style="--tmin:640px"><table>
<thead><tr><th>步骤</th><th>做什么</th><th>白酒案例里</th></tr></thead>
<tbody>
<tr><td class="nw">1 定问题</td><td>列出团队常问、又常答不一致的问题，并写好标准答案</td><td>“2021-01-04 沪深300里的白酒股，2019 年净利润合计多少”，答案 769.37 亿元</td></tr>
<tr><td class="nw">2 拆对象和关系</td><td>问题涉及哪些东西、怎么相连、每条关系带哪些时间</td><td>公司、指数、行业、利润表；成分关系带调入日和调出日</td></tr>
<tr><td class="nw">3 写口径和规则</td><td>每个指标取哪个字段、哪种报表、哪个版本；必须遵守哪些规则</td><td>“净利润”= 合并报表归母净利润；取数必须给观察日</td></tr>
<tr><td class="nw">4 对上现有数据</td><td>每个对象、关系、指标对应哪张表、哪个字段。事实留在原库，不搬</td><td>对应聚源 LC_IndexComponent、LC_ExgIndustry、LC_IncomeStatementAll</td></tr>
<tr><td class="nw">5 用问题集验收</td><td>拿第 1 步的问题去测，对不上就回去改定义</td><td>4 次运行都是 8 家、769.37 亿元</td></tr>
</tbody></table></div>

<h3>写成什么形式：从 JSON 开始</h3>
<p>个人或小组起步，用 JSON 就够了：每个指标写一段定义，再用一个钩子在每次提问前，把问题里提到的指标定义自动加入上下文。</p>
<div class="rung"><div class="code">
<span class="lb">ontology/metrics.json：一个指标的完整定义</span>{pre(JSON_FULL)}
<span class="lb">hooks/inject_ontology.py：提问前注入命中的定义</span>{pre(HOOK)}
<span class="lb">.claude/settings.json：登记钩子（以 Claude Code 为例）</span>{pre(HOOK_CFG)}
</div></div>
<p>当概念有多层分类、需要机器自动推理，或者要在部门之间、机构之间共享时，再改用 OWL / Turtle 这类标准语言，并用 SHACL 做校验。这是公司级的数据治理工作，需要既懂业务又懂系统的人牵头。</p>
<div class="rung t3"><div class="code">
<span class="lb">quant.ttl：类、属性和推理规则（基于本仓库 quant_ext.ttl 整理）</span>{pre(TTL)}
<span class="lb">shapes.ttl：SHACL 校验规则（摘自本仓库 shapes.ttl）</span>{pre(SHACL)}
</div></div>

<h3>怎么交给 Agent：看出错的代价</h3>
<div class="tbl" style="--tmin:640px"><table>
<thead><tr><th>方式</th><th>做法</th><th>规则由谁保证</th><th>适合</th></tr></thead>
<tbody>
<tr><td class="nw">注入提示词</td><td>把相关定义放进上下文，模型照着定义自己取数，上面的钩子就是这种</td><td>模型自觉遵守</td><td>个人使用，错了自己能发现</td></tr>
<tr class="hl"><td class="nw">做成工具</td><td>程序读定义、生成查询、检查参数，模型只选工具、填参数</td><td>程序强制执行</td><td>多人共用，或结果要进入正式流程</td></tr>
</tbody></table></div>
<p>白酒案例用的是第二种。工具通常通过 MCP 提供给 Agent：MCP 是一种接口标准，让 Claude Code 等不同的 Agent 用同一种方式接上这些工具。它只负责连接，取数对不对，靠的是背后按定义执行的程序。</p>
<details class="tech"><summary>白酒案例里，模型看到的 get_metric 工具定义</summary>{pre(TOOL_FULL)}</details>
<p class="remember"><span>要点</span>先按五步把本体建出来。写成 JSON 还是 OWL，看规则多复杂、共享范围多大；注入提示词还是做成工具，看出错的代价。</p>
'''

END = '\n' + h2('end') + '''
<dl class="oneline">
  <div><dt>为什么</dt><dd>AI 难以进入生产，很多时候是因为它不知道业务规则。</dd></div>
  <div><dt>是什么</dt><dd>本体把对象、关系、口径和规则写成程序能读的定义，并且让每条事实都带时间。</dd></div>
  <div><dt>怎么做</dt><dd>本体规定规则，运行层执行，Agent 只在开放的范围里工作。从一个经常算不一致的指标开始。</dd></div>
</dl>
'''

QA = '\n' + h2('qa') + '''
<dl class="qa">
<div><dt>运行层是不是另一个训练好的 Agent？</dt><dd>不是，它是普通程序。负责把名称换成代码、按定义生成查询、检查日期和参数、记录日志。模型只能提出请求，执行由程序完成。</dd></div>
<div><dt>和数据字典、知识库有什么不同？</dt><dd>数据字典写给人看。知识库（RAG）存的是文档，帮模型找资料。本体存的是规则，决定什么数算对。三者可以并存：知识库找原文，本体管口径和时间。</dd></div>
<div><dt>个人有必要做吗？</dt><dd>个人不必搭系统。把常用指标和口径写成一个 JSON，用钩子注入提示词就够了，成本很低，效果马上能看到。</dd></div>
<div><dt>能提高收益吗？</dt><dd>本体不直接产生 alpha。它减少取数错误和前视偏差，让研究更可信。关系类因子能不能赚钱，要单独做样本外检验，见<a href="#appx-a">附录 A</a>。</dd></div>
<div><dt>能不能让 AI 自动生成本体？</dt><dd>可以帮忙起草，不能代替验收。NVIDIA 和微软都有起草工具；公开评测里，金融领域自动抽取的分数明显偏低。如果起草加人工认证的总工时不比手写少，就不值得用。见<a href="#appx-c">附录 C</a>。</dd></div>
<div><dt>公募、券商现在能落地吗？</dt><dd>短期内最现实的是个人和小组层面。公司级需要管理层推动，还要有懂业务的人牵头。Palantir 在金融业公开的案例主要是反洗钱、核保和客户运营，投研案例很少。</dd></div>
<div><dt>必须用图数据库吗？</dt><dd>不必。几张普通的表放在自己熟悉的数据库里就能起步：实体主数据、术语表、指标定义、带时间的关系表。完整路线见<a href="#appx-d">附录 D</a>。</dd></div>
<div><dt>和 GraphRAG 是什么关系？</dt><dd>GraphRAG 先把文档抽成图，再沿图检索。它对跨文档、多跳的问题有帮助，查单个事实时反而不如普通检索。它解决的是“找资料”，本体解决的是“什么算对”。</dd></div>
</dl>
'''

def appx(aid, title, body):
    return f'<details class="appx" id="{aid}"><summary>{title}</summary>\n{body}\n</details>\n'
APPX = '\n' + h2('appendix') + '''
<p class="guide">研究证据、完整实施路线和参考资料。</p>
''' + appx('appx-a', '附录 A　本体能支撑的七类投研问题', fix(seg(536, 606), True)) \
    + appx('appx-b', '附录 B　证据：大模型在投研里常犯的错，以及哪些办法有效', fix(seg(610, 616) + '\n' + seg(649, 686), True)) \
    + appx('appx-c', '附录 C　让 AI 画地图：自动本体', fix(seg(845, 886), True)) \
    + appx('appx-d', '附录 D　实施路线、风险和最小实现', fix(seg(889, 914) + '\n' + seg(916, 1026), True)) \
    + appx('appx-e', '附录 E　Palantir 官方网页和金融业现状', fix(seg(444, 464), True)) \
    + appx('appx-f', '附录 F　词汇表和延伸阅读', fix(seg(1028, 1090), True)) \
    + fix(seg(1091, 1093)) + '\n</main>\n</div>\n\n'

SCRIPT = seg(1097, 1201) + '\n\n' + seg(1247, 1282)
out = (head + '\n</head>\n<body>\n\n' + TOC + '\n' + HERO + WHY + WHAT + OP + PIT + DEMO_HTML + LAND + END + QA + APPX
       + SCRIPT + '\n\n</body>\n</html>\n')
for bad in ['分钟版', '客户问到', '客户常问', '这一节记住', '讲座']:
    assert bad not in out, bad
DST.write_text(out, encoding='utf-8')
print('写入', DST, len(out))
