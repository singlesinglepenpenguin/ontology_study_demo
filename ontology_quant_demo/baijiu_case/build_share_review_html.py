#!/usr/bin/env python3
"""从用户保留的分享版生成独立复盘版，不写原文件。

旧生成器依赖的《投研本体入门.html》已不在工作区，故以现有分享版为只读基线，
保留图表、交互与附录；所有本次文案和展示修改在本文件维护。
"""
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
SRC = BASE / '投研本体入门_分享版.html'
DST = BASE / '投研本体入门_分享版_复盘修订版.html'
original = SRC.read_text(encoding='utf-8')


def change(text: str, old: str, new: str) -> str:
    if old not in text:
        raise ValueError(f'基线内容已变化，未找到：{old[:80]}')
    return text.replace(old, new)


def between(text: str, start: str, end: str) -> str:
    return text[text.index(start):text.index(end, text.index(start))]



out = original
out = change(out, '<title>投研本体入门</title>', '<title>投研本体入门 · 分享版</title>')
out = change(out, '</style>\n</head>', '''
.readpath{font-size:18px;font-weight:600;line-height:1.8;margin:16px 0;padding:12px 0;border-block:1px solid var(--line)}
</style>
</head>''')
for old, new in [('本体的定义与要素','名词：有什么、怎么连'),('从语义到行动','动词：怎么算、怎么做'),('时点一致性与前视偏差','时间：站在哪一天做')]:
    out = change(out, old, new)
out = change(out, '名词：有什么、怎么连：一张人和机器共用的业务地图', '名词：一张人和机器共用的业务地图')
out = change(out, '<p class="lede">AI 让个人效率提升很多，放进团队和公司的生产流程却常常用不起来。一个主要原因是它不认识具体的业务：哪个代码对应哪家公司，净利润按什么口径取，某条信息当时是否已经公开，谁有权修改什么。本体是一种方法，把这些写成 AI 和程序都能读的定义。</p>', '<p class="lede">AI 能帮一个人更快地完成任务。要让团队共同使用，还得说清：我们说的是同一个对象吗，按同一个口径算吗，谁可以改什么？本体把这些业务约定写成共享定义，再由程序执行。</p>\n  <p class="readpath">名词：有什么、怎么连 → 动词：怎么算、怎么做<br>时间与权限：限定这些动作在什么条件下成立</p>')
out = change(out, '一张业务地图：有什么东西、怎么连、用什么口径、守什么规矩，写成程序能读的形式。', '一张共同的业务地图：先认清对象和关系，再规定可以对它们做哪些计算和操作。')
out = change(out, '最典型的是时点。每条事实都带时间，人做回测和 Agent 复盘都只能看到当时已经公开的信息。', '取数和复盘要用当时可知的信息；写入和审批要遵守权限。时间与权限都由运行程序检查。')
out = change(out, '事实核实截至 2026 年 11 月。', '资料与实测记录截至 2026 年 11 月。')
out = change(out, '<p>过去一年，研究员用 AI 写代码、读研报、整理纪要，个人效率提升很明显。放到团队和公司层面，提升往往不大。不少公司已经开始压缩 AI 预算，因为投入之后，整体效率没有明显变化。</p>', '<p>研究员用 AI 写代码、读研报、整理纪要，可以更快地产出结果。但团队还要回答另一个问题：这些结果能不能按同一套标准检查、复用？</p>\n<p>举个假设：以前一个研究员每周交两个因子，现在交三十个。产量上来了，如果每个人对“净利润”的口径都不同，负责人就要重新核对每份代码。<b>个人做得更快，不等于团队能更快地验收。</b>今天只讨论其中一个障碍：业务定义和执行规则没有共享。</p>')
out = change(out, '本体这个词近来被频繁提起，很大程度上是因为 Palantir。', 'Palantir 将本体用于连接企业的数据与业务流程。')
out = change(out, 'AI 难以进入生产，很多时候是因为它不知道业务规则。本体就是把规则写下来。', '团队要复用 AI 的结果，先得共享业务定义与规则。接下来先讲名词，再讲动词。')
out = change(out, '茅台、贵州茅台、600519、600519.SH 是不是同一个东西？有 A 股和 H 股的公司要不要分开？', '“贵州茅台”指公司，600519.SH 指它发行的 A 股；简称如何对应到对象？同一公司的 A 股和 H 股要怎样区分？')
out = change(out, '净利润可以是归母或合并、单季或累计、首版或修订版。', '净利润可以含或不含少数股东损益；报表可以是合并或母公司；期间可以是单季或累计，版本也可能不同。')
out = change(out, '<p>五个词的含义：有什么东西（类），具体是哪一个（个体），身上有什么信息（属性），和谁相连（关系），哪些写法合法（规则）。</p>', '<p>五个词的含义：有什么东西（类），具体是哪一个（个体），身上有什么信息（属性），和谁相连（关系），哪些写法合法（规则）。<b>公司与它发行的股票是两个对象</b>，通过“发行”相连。“已经发行了股票”是一条关系。</p>')
out = change(out, '数据字典是写给人看的说明；本体是写给程序用的规则，比数据字典多了关系和约束；', '数据字典重点解释字段；本体重点定义共享概念、关系和约束；')
out = change(out, '<td class="nw">人</td><td>这个字段什么意思', '<td class="nw">人和程序</td><td>这个字段什么意思')
out = change(out, '<h3>金融业已有的公共本体：FIBO</h3>', '<details class="tech"><summary>延伸：金融业的公共本体 FIBO</summary>')
out = change(out, '<p>2008 年金融危机时，监管发现各家机构对同一种合同、同一个交易对手叫法不同，风险数据汇总不起来。后来行业一起编了一套共同定义，叫 FIBO（金融业务本体），免费公开。看它怎么定义普通股：</p>', '<p>FIBO（金融业务本体）是一套公开的金融概念定义，可以用来参考概念如何分类、关联。看它怎么定义普通股：</p>')
out = change(out, '上层规定了金融工具要有发行人和计价货币，下层的普通股就不用重复写。', '上层适用的定义可以被下层复用，不必在每个具体对象上重复写。')
out = change(out, '<h3>写下来以后，程序能多做什么</h3>', '</details>\n<h3>写下来以后，程序能多做什么</h3>')
out = change(out, '如果抽取时把“研发部”填成供应商，规则会直接报错', '规则明确两端必须是公司，且运行程序执行了校验时，把“研发部”填成供应商就会报错')
out = change(out, '甲控股乙、乙控股丙，可以推出甲间接控制丙。这条事实不需要人手写。', '若已确认甲控制乙、乙控制丙，并定义了相应传递规则，可以推出甲间接控制丙。持股比例本身不能直接等同于控制。')

op_old = between(out, '<h2 id="op">', '<h2 id="pit">')
op_figure = between(op_old, '<figure class="fig">', '<p class="remember">')
op = '''<h2 id="op"><span class="n">02</span>动词：怎么算、怎么做</h2>
<p>前面把名词说清楚了：有哪些公司、因子、财报，它们怎么相连。接下来问：<b>我们可以对这些对象做什么？</b>“按口径取数”和“批准因子上线”都是动词，区别在于是否改变正式业务状态。</p>
<div class="tbl" style="--tmin:600px"><table>
<thead><tr><th>从名词到动词</th><th>回答什么</th><th>投研例子</th></tr></thead><tbody>
<tr><td>语义层：名词</td><td>有什么，怎么连，是什么口径</td><td>公司、证券、因子、财报及其关系</td></tr>
<tr class="hl"><td>动能层：动词</td><td>怎么算；谁能做；做完怎么记</td><td>读算：筛公司、取利润；写入：提交申请、批准上线</td></tr>
<tr><td>动态层：情景推演</td><td>改变一个假设，结果怎样</td><td>在副本里假设甲手机砍单 30%，计算哪些持仓涉及这条风险</td></tr>
</tbody></table></div>
<h3>先分清两种动词</h3>
<div class="vs">
<div><b class="h">读和算：Function</b>输入对象、口径和观察日，返回名单、数字和依据。比如“取当时白酒股的净利润”，不改变正式业务状态。</div>
<div><b class="h">改变状态：Action</b>输入申请、依据和操作者，检查权限与条件，再写入结果。比如“批准因子上线”，要留下谁、何时、依据什么批准的记录。</div>
</div>
<p>后面的白酒案例演示第一种；下面的因子入库演示第二种。它们都在同一张业务地图上工作。</p>
<h3>动能层举例：把“因子入库”写成一个操作</h3>
<p>这里把“因子入库”限定为<b>批准进入正式模型</b>，不只是把文件存起来。新因子原本是研究结果，批准后才参与组合计算。以下是一套示意审批流程：</p>
<div class="tbl" style="--tmin:600px"><table>
<thead><tr><th>环节</th><th>规定</th><th>谁来执行</th></tr></thead><tbody>
<tr><td>发起</td><td>提交因子、回测报告和入库申请，状态进入“待审批”</td><td>研究员或代理其工作的 Agent</td></tr>
<tr><td>检查</td><td>按已配置的标准检查报告、时点数据证明与样本外指标；材料缺失或指标不达标则退回</td><td>运行程序；代码是否如实使用时点数据还需审查</td></tr>
<tr class="hl"><td>批准／否决</td><td>在本例中，批准权限只给组合经理；Agent 没有批准工具</td><td>组合经理</td></tr>
<tr><td>状态变化</td><td>批准后变为“已上线”，由已连接的模型流程使用；否决也记录原因</td><td>运行程序</td></tr>
<tr><td>留痕</td><td>记录谁提交、依据哪份报告、谁批准或否决、发生时间</td><td>运行程序</td></tr>
</tbody></table></div>
<p>本体定义动作、条件与角色；<b>运行层负责检查权限、执行和记录</b>。半年后，团队才能复盘哪些因子被采用、哪些被否决以及当时的依据。这里让 Agent 只能提议，是本例的权限设计。</p>
<h3>动态层：先试算，再决定要不要做</h3>
<p>沿用开头的手机砍单例子。把关系和持仓固定在一个观察日，只改变“砍单幅度”这个假设，在副本上计算：</p>
<div class="tbl" style="--tmin:560px"><table>
<thead><tr><th>试算步骤</th><th>本例怎么做（虚构、简化模型）</th></tr></thead><tbody>
<tr><td>给定输入</td><td>假设甲手机砍单 30%；乙声学有 40% 的收入来自甲手机</td></tr>
<tr><td>明确假设再算</td><td>假设订单同比例传导为收入变化，且没有替代订单：乙的收入影响估计为 30% × 40% = 12%</td></tr>
<tr><td>对照组合</td><td>沿供应关系列出相关公司，再对照组合持仓，得到需要进一步检查的名单</td></tr>
</tbody></table></div>
<p><b>12% 表示这组假设下的收入影响估计。</b>看完结果，可以继续比较不同砍单幅度，或者提交减仓建议；真实持仓要经过后续审批与执行才会变化。</p>
<p>把已知的关系与明确的计算假设放在一起，就能比较不同情景，再决定采取什么动作。</p>
<details class="tech"><summary>术语与官方来源</summary>
<p>“语义、动能、动态”来自 <a class="pl" href="https://www.palantir.com/platforms/foundry/" target="_blank" rel="noopener">Foundry 产品页</a>。<a class="pl" href="https://www.palantir.com/docs/foundry/ontology/overview-ontology-scenario" target="_blank" rel="noopener">Scenarios 文档</a>说明了隔离情景的用途；这里用隔离的业务副本解释情景推演。本文按业务效果区分只读计算与状态写入；实际 <a class="pl" href="https://www.palantir.com/docs/foundry/functions/overview" target="_blank" rel="noopener">Function</a> 也可以为 <a class="pl" href="https://www.palantir.com/docs/foundry/action-types/overview" target="_blank" rel="noopener">Action</a> 提供写入逻辑。</p>
</details>
'''
op += op_figure + '<p class="remember"><span>要点</span>名词说清有什么；动词说清怎么算、怎么做。推演先算假设，正式操作再改状态。</p>\n'
out = out.replace(op_old, op)

out = change(out, '<p>本体对量化研究最直接的价值是<b>时点</b>，英文叫 point-in-time，简称 PIT。量化研究里很常见、也很隐蔽的一个错误叫<b>前视偏差</b>：做历史研究时，用了那个时点还不知道的信息。</p>', '<p>刚才我们会算影响、也知道谁能批准。但还缺一个输入：<b>站在哪一天算？</b>同一个取数或推演动作，如果拿错了那一天可知的事实，算得再准确，也是在回答另一个问题。</p>\n<p>这就是时点（point-in-time，PIT）为什么重要。做历史研究时用了当时还不知道的信息，叫<b>前视偏差</b>。下面固定砍单幅度和持仓，只换地图版本，看答案如何改变。</p>')
out = change(out, '多算会让回测看起来比实盘准，漏算会让当时真实存在的风险被漏掉。', '多算会把后来才知道的关系带回过去，漏算会让当时真实存在的风险被漏掉。偏差方向取决于策略，不能一概说收益一定被高估。')
out = change(out, '程序只返回那一天以前已经披露的事实。', '程序只返回观察时点已披露、且对所问时点有效的事实。')
out = change(out, '如果把晚上才发布的公告算到当天收盘价上，回测收益就会被高估。', '如果用晚上才发布的公告决定当天收盘时的交易，就用了交易时还不知道的信息。')
out = change(out, '历史回填时，系统拿到的时间没有意义，要用公告时间；实盘中取公告时间和入库时间的较晚者。', '模拟市场当时可知的信息，用历史公告时间；复盘本系统实际能否交易，还要考虑实际入库时间与执行延迟。后来补录的时间不能冒充当年的接收时间。')
out = change(out, '15:00 后的公告映射到下一交易日开盘', '按交易规则映射到发布后的可执行时点；本例为下一交易日开盘')
out = change(out, '全部为虚构数据，只用来说明逻辑。收入影响 = 砍单幅度 × 沿途各级收入占比。', '全部为虚构数据，假设订单变化按收入占比线性传导、没有替代订单。收入影响估计 = 砍单幅度 × 沿途各级收入占比，不是利润或股价预测。沙盘为简化演示，将关系披露与生效合并到月份；真实实现需分别记录。')
out = change(out, '庚银行和甲手机没有关系，所以不受影响。把地图换成今天的，看看会错在哪。', '这张示意图未记录庚银行的相关路径，本模型不计入它；这不代表现实中绝无其他风险。切换地图，比较结果。')

out = change(out, '<p>问题只有一句话，但包含四个要素，每一个都可能取错：</p>', '<p>把前面的地图和动作缩小到一个能验算的问题。<b>2019 年回答“哪一年的业绩”，2021-01-04 回答“当时能知道什么”</b>，两个时间各管一件事。</p>\n<p class="readpath">认对象 → 定口径 → 筛当时的名单 → 取当时可见的数并加总</p>\n<p>对象、关系和指标是名词；识别、筛选、取数和加总是只读动词。先看它们各自需要哪些约定：</p>')
out = change(out, '每家公司的利润，模型都记得很准，比如贵州茅台 412.06 亿元、五粮液 174.02 亿元。', '这几次记录里，模型给出的贵州茅台 412.06 亿元、五粮液 174.02 亿元与本地数据相符。')
out = change(out, '按聚源的成分记录，前三家从未进入沪深300，水井坊 2013 年已被调出。', '在本地下载的成分记录覆盖范围内，口子窖、迎驾贡酒、酒鬼酒没有入选记录，水井坊 2013 年已被调出。')
out = change(out, '模型不缺知识，缺的是“那一天谁在指数里”这类带时间的事实。它只能凭记忆回答，给不出来源，也无法自己核对。', '这组记录暴露的问题是：记对几个利润数字，不代表名单也对。没有接入可核对的时点数据，就无法仅凭答案确认“那一天谁在指数里”。')
out = change(out, '换成人工直接查数据库。几种常见写法都能正常运行，也都不报错，结果却各不相同：', '我们在同一份数据上构造了五种查询写法：一条按约定取数，另外四条有意改错条件。它们都能运行，却得到不同结果；这说明“查询能跑通”并不足以判断业务口径正确。')
out = change(out, '<p>本体要做的，是把四个要素的规则写成程序能读的定义。这个案例的本体是一个 JSON 文件，核心是三部分，下面是原文：</p>', '<p>这道题需要三条共享约定：<b>“白酒”按指定行业分类识别；名单取观察日有效的指数与行业交集；本题未另行指定时，“净利润”默认指合并报表归母净利润，只取观察日已披露的版本。</b>用户另有明确口径时，按对应定义取数。</p>\n<p>定义写在 JSON 中，运行程序负责实现相应过滤、计算和检查。文字规则本身不会自动变成执行代码。</p>\n<details class="tech"><summary>展开本体原文：关系、指标与规则</summary>')
out = change(out, '规则：运行层逐条执行', '规则约定：需由运行程序和调用流程落实')
out = change(out, '<h3>第四步：Agent 通过运行层取数</h3>', '</details>\n<h3>第四步：Agent 通过运行层取数</h3>')
out = change(out, '<p>运行层是一段普通的 Python 程序，读取这份定义，向模型开放四个工具。模型看不到表名和字段名，只能选工具、填参数；查询怎么写、交集和加总怎么算，都由程序完成。</p>', '<p>运行层是一段普通的 Python 程序。Agent 理解问题、选择工具、填写参数；程序按定义筛选和计算，返回结果与依据。四个业务动作依次完成这道题：</p>\n<div class="tbl" style="--tmin:560px"><table><thead><tr><th>业务动作</th><th>得到什么</th></tr></thead><tbody>\n<tr><td>1 认对象</td><td>“沪深300”对应 000300；“白酒”对应申万行业分类</td></tr>\n<tr><td>2 定口径</td><td>本题用合并报表、年度累计、归母净利润</td></tr>\n<tr><td>3 筛名单</td><td>2021-01-04 有效的成分 300 只、白酒股 18 只，程序取交集得到 8 家</td></tr>\n<tr><td>4 取数并加总</td><td>取这 8 家 2019 年、观察日已披露的财报版本，合计 769.37 亿元，并附披露日与版本</td></tr>\n</tbody></table></div>\n<details class="tech"><summary>展开技术回放：架构、工具调用与查询条件</summary>')
out = change(out, '工具清单由定义自动生成，比如', '工具参数中的部分选项由定义生成，比如')
out = change(out, '第 4、5 步，运行层按定义生成的查询条件如下（保存在审计记录里，模型看不到）：', '第 4、5 步，运行层采用的查询条件说明如下（保存在审计记录里，也随工具结果返回）：')
out = change(out, '<p>最终返回的明细：</p>', '</details>\n<p>最终返回的明细：</p>')
out = change(out, '<p class="guide">4 次 Agent 运行中，有 1 次在 769.37 亿元之外，额外取了“含少数股东损益”口径（807.14 亿元）作为对照，并在回答中分列标注。</p>', '<p class="guide">记录来自本例的 4 次运行。其中 1 次还查询了含少数股东损益的 807.14 亿元，并分列标注。本案例展示了数据、共享定义和取数工具配合的结果。</p>')
out = change(out, '<p>这个对比也显示了本案例本体的边界：它只登记了正式利润表，没有登记经营情况公告和业绩快报，所以 Agent 只能回答“看不到”。本体覆盖了哪些数据，Agent 才能使用哪些数据；要回答这类问题，需要把快报、预告作为事件登记进本体。</p>', '<p>这里的“看不到”只指<b>本接口尚无当时可用的正式年报数</b>，不能说市场没有任何信息。经营公告、快报和正式年报是不同对象，需要分别登记。</p>\n')
out = change(out, '模型记得数字，却记不清“当时”。把对象、范围、口径和时间写成规则，由运行层执行，同一个问题才能稳定地得到同一个可追溯的答案。', '本体写清名词和口径；运行层提供受约束的读算动作；Agent 调用并解释。已有 4 次记录得到相同主结果，依据可追溯。')

land_old = between(out, '<h2 id="land">', '<h2 id="end">')
tech = between(land_old, '<h3>写成什么形式：从 JSON 开始</h3>', '<h3>怎么交给 Agent：看出错的代价</h3>')
tech = change(tech, '个人或小组起步，用 JSON 就够了：每个指标写一段定义，再用一个钩子在每次提问前，把问题里提到的指标定义自动加入上下文。', '下面的示例分别展示定义的保存、提示注入、推理与校验。JSON 是定义的保存格式；钩子只把定义交给模型阅读，并不强制执行。')
tech = change(tech, '当概念有多层分类、需要机器自动推理，或者要在部门之间、机构之间共享时，再改用 OWL / Turtle 这类标准语言，并用 SHACL 做校验。这是公司级的数据治理工作，需要既懂业务又懂系统的人牵头。', '需要标准化的概念推理或跨系统交换时，可以评估 OWL；SHACL 用于声明数据校验规则。')
land = '''<h2 id="land"><span class="n">05</span>本体怎么落地：从刚才这道题倒着建</h2>
<p>白酒案例已经给出最小起点。把“为什么是这 8 家、为什么取这几个版本”的依据留下来，让下一位研究员和另一个 Agent 也能复用。</p>
<h3>仍然是五步，先做业务约定</h3>
<div class="tbl" style="--tmin:640px"><table><thead><tr><th>步骤</th><th>白酒案例里，具体交付什么</th></tr></thead><tbody>
<tr><td>1 定问题与验收依据</td><td>写清观察日、行业分类、指标口径；人工核对 8 家名单、财报版本与加总，不能只记一个 769.37</td></tr>
<tr><td>2 拆名词和关系</td><td>公司、证券、指数、行业、财报；谁属于指数、谁归入行业、公司披露哪份财报；关系带时间与来源</td></tr>
<tr><td>3 定口径与边界</td><td>本题默认合并报表归母净利润；只取观察日已披露版本；未披露则返回缺失，有歧义则澄清</td></tr>
<tr><td>4 接数据、做动词</td><td>对上现有数据，做出认对象、查口径、筛名单、取数工具。需要写入业务状态时，再定义权限、审批和留痕</td></tr>
<tr><td>5 用正反例验收</td><td>正常题核对名单与数值；改到年报未披露日应不给年报数；换歧义名称应澄清。结果不符，查定义、数据或程序</td></tr>
</tbody></table></div>
<h3>四张表起步，再配上可执行的动作</h3>
<p>五步是建设顺序，四张表承载过程中整理出的业务内容：</p>
<div class="tbl" style="--tmin:600px"><table><thead><tr><th>整理什么</th><th>白酒案例中的一条内容</th></tr></thead><tbody>
<tr><td>实体主数据</td><td>公司与证券的对应；“沪深300”的唯一编号</td></tr>
<tr><td>术语表</td><td>“白酒”属于哪套分类；本题“净利润”默认哪种口径，有歧义怎么办</td></tr>
<tr><td>指标定义</td><td>归母净利润对应字段、合并报表、年度期间、版本选择与单位</td></tr>
<tr><td>带时间的关系表</td><td>证券属于哪个指数、公司归哪个行业；起止时间、可知时间、来源</td></tr>
</tbody></table></div>
<p>四张表是整理业务的起点，可保存在普通数据库或配置文件中。<b>表里写定义，程序把定义落实为动作。</b>白酒题先做只读工具即可；因子上线再加动作定义和审批记录。业务负责人确认含义和权限，技术同事实现，双方拿问题验收。</p>
<h3>最后再选保存格式和接入方式</h3>
<p>起步可以用 JSON 保存定义，像白酒案例一样让程序读取。把定义塞进提示词，能帮助模型理解；要检查时点和口径，还需要执行这些检查的工具。MCP 是把工具接给 Agent 的一种方式，本案例保存的运行记录使用的是函数工具调用。</p>
<p>并非所有研究过程都要标准化。先统一那些应当一致的对象、指标和可执行规则；投资假设、观点和探索性研究仍然可以不同。规则变化后要记版本，并重新验收受影响的工具。</p>
'''
land += '<details class="tech" id="land-tech"><summary>技术示例：JSON、钩子、OWL / SHACL</summary>\n' + tech + '</details>\n'
land += '<p class="remember"><span>要点</span>一个真实问题 → 写清名词、关系和规则 → 做出受约束的动词 → 用结果与拒答情形验收。</p>\n'
out = out.replace(land_old, land)
out = change(out, 'AI 难以进入生产，很多时候是因为它不知道业务规则。', 'AI 的个人产出要变成团队可复用的结果，需要共享定义和执行规则。')
out = change(out, '本体把对象、关系、口径和规则写成程序能读的定义，并且让每条事实都带时间。', '先用名词说清对象、关系和口径，再用动词说清怎么算、怎么改；时间与权限限定动作的条件。')
out = change(out, '数据字典写给人看。知识库（RAG）存的是文档，帮模型找资料。本体存的是规则，决定什么数算对。', '数据字典解释字段，知识库与检索帮助找到资料，本体定义共享概念、关系和约束。')
out = change(out, '个人不必搭系统。把常用指标和口径写成一个 JSON，用钩子注入提示词就够了，成本很低，效果马上能看到。', '先整理一个常用问题的对象、口径和验收依据。JSON 加提示注入可以辅助理解；若结果用于正式研究，关键条件仍应由程序检查。')
out = change(out, '<dl class="qa">', '<dl class="qa">\n<div><dt>是否要求把所有业务流程都标准化？</dt><dd>不需要。先统一应当一致的对象、口径与可执行规则；研究假设与观点可以不同。规则变化要留版本并重验受影响的工具。</dd></div>\n<div><dt>本体是不是一个巨大的 Skill？</dt><dd>Skill 侧重某项任务怎么做；本体侧重多个任务共同使用的对象、含义、关系和约束。它们可以配合，文件放在哪里不决定它属于哪一层。</dd></div>')

out = change(out, '规矩只写一次，所有人、所有程序共用</b>。', '规矩只写一次，所有人、所有程序共用</b>。例如一个 Agent 构建因子，另一个 Agent 审查因子，两者先使用同一份指标定义，才能核对计算是否一致。')
out = change(out, '<p class="remember"><span>要点</span>名词说清有什么；动词说清怎么算、怎么做。推演先算假设，正式操作再改状态。</p>', '<p>把对象、关系、动作和动作结果连起来，业务在系统里就有了可更新的对应：对象发生了什么，谁做了什么，当前处于什么状态，都能继续被查询和使用。这是把本体理解为<b>业务的数字孪生</b>的一种方式。</p>\n<p class="remember"><span>要点</span>名词说清有什么；动词说清怎么算、怎么做。推演先算假设，正式操作再改状态。</p>')
out = change(out, '<h2 id="demo"><span class="n">04</span>案例实测：白酒股取数</h2>', '<h2 id="demo"><span class="n">04</span>案例实测：白酒股取数</h2>\n<p>本体可以从一个确定的业务环节用起。研究观点可以不同，取数时的对象、口径和时间应先对齐。下面只看取数这个环节。</p>')
out = change(out, '<h3>第三步：把规则写进本体</h3>', '<p>名单不稳、口径不同，最后都会变成答案不同。下一步把这些判断提前写清，供每次查询复用。</p>\n<h3>第三步：把规则写进本体</h3>')
out = change(out, '<h2 id="land"><span class="n">05</span>本体怎么落地：从刚才这道题倒着建</h2>', '<h2 id="land"><span class="n">05</span>本体怎么落地：从刚才这道题倒着建</h2>\n<p>刚才展示的是使用过程：Agent 按定义把问题回答出来。落地时，把这条路径反过来整理：为了让它这样回答，我们要提前准备什么？</p>')
out = change(out, '<h3>最后再选保存格式和接入方式</h3>', '<h3>谁来建，怎么交给 Agent</h3>\n<p>业务人员确认对象、口径和权限，技术人员把它们接到数据与动作上。AI 可以辅助起草概念和关系，再用已确认的问题检验。先做一个小范围，随使用逐步补齐。</p>')

out = change(out, '</style>', '''
/* 沿用地图配色：蓝色定义，紫色关系，绿色执行；连线表示依赖或先后。 */
.logic-flow{display:flex;align-items:stretch;gap:12px;margin:18px 0}
.logic-flow .node{flex:1;min-width:0;padding:14px;background:var(--sunk);border-top:3px solid var(--obj);line-height:1.65}
.logic-flow .node b{display:block;margin-bottom:7px;color:var(--fg)}
.logic-flow .node small{display:block;font-size:13px;color:var(--muted)}
.logic-flow .arrow{align-self:center;color:var(--muted);font-size:24px}
.logic-flow .node.rule{background:var(--link-soft);border-color:var(--link)}
.logic-flow .node.action{background:var(--act-soft);border-color:var(--act)}
.logic-flow .node.gap{background:var(--risk-soft);border-color:var(--risk)}
.diagram-note{padding:12px 0 0;border-top:1px solid var(--line);color:var(--muted);font-size:14px;max-width:none}
.shared-lines{display:grid;grid-template-columns:110px minmax(0,1fr);gap:16px;margin:18px 0;line-height:1.65}
.shared-lines .side{font-weight:700;padding-top:12px}
.shared-lines .lane{display:grid;grid-template-columns:1fr 30px 1fr;align-items:center;gap:8px;padding:10px 0;border-bottom:1px solid var(--line)}
.shared-lines .lane:last-child{border:0}
.shared-lines .center{text-align:center;color:var(--link)}
.shared-lines .shared{background:var(--link-soft);padding:14px;border-left:3px solid var(--link)}
.shared-lines .shared b,.shared-lines .shared small{display:block}
.shared-lines small{color:var(--muted);font-size:13px}
.compare-ops{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin:18px 0}
.compare-ops>div{border-top:3px solid var(--link);padding-top:12px}
.compare-ops>div:last-child{border-color:var(--act)}
.compare-ops h4{font-size:16px;margin-bottom:10px}
.compare-ops .facts{padding:12px;background:var(--sunk);line-height:1.9;font-size:14px}
.compare-ops .derived{margin-top:12px;padding-top:10px;border-top:2px dashed var(--link);color:var(--link);font-weight:600}
.compare-ops .path-result{margin-top:12px;padding-top:10px;border-top:2px solid var(--act);color:var(--act-ink);font-weight:600}
.two-routes{display:grid;grid-template-columns:100px 1fr 30px 1.15fr;gap:14px;align-items:center;margin:20px 0;font-size:14px;line-height:1.7}
.two-routes .route-label{font-weight:700;color:var(--fg)}
.two-routes .route-input{padding:12px;background:var(--sunk)}
.two-routes .route-output{padding:12px;border-left:3px solid var(--act)}
.two-routes .route-output.memory{border-color:var(--evt)}
.two-routes .arrow{color:var(--muted);font-size:22px;text-align:center}
.runtime-map{display:grid;grid-template-columns:1fr 36px 1.45fr 36px 1fr;grid-template-rows:auto auto;align-items:center;gap:14px 0;margin:20px 0;font-size:14px;line-height:1.8}
.runtime-map .part{padding:14px;border:1px solid var(--line);background:var(--sunk)}
.runtime-map .part b{display:block;font-size:16px}
.runtime-map .defs{grid-column:3;grid-row:1;background:var(--link-soft);border-color:var(--link);text-align:center;position:relative;margin-bottom:15px}
.runtime-map .defs::after{content:'↓ 读取';position:absolute;top:100%;left:calc(50% - 24px);font-size:12px;color:var(--link)}
.runtime-map .agent{grid-column:1;grid-row:2}
.runtime-map .run{grid-column:3;grid-row:2;background:var(--act-soft);border-color:var(--act)}
.runtime-map .data{grid-column:5;grid-row:2}
.runtime-map .edge{grid-row:2;text-align:center;color:var(--muted);font-size:23px}
.runtime-map .edge.a{grid-column:2}.runtime-map .edge.b{grid-column:4}
.road-steps{list-style:none;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:20px;margin:22px 0}
.road-steps li{position:relative;border-top:2px solid var(--obj);padding-top:12px;line-height:1.65;margin:0}
.road-steps li:not(:last-child)::after{content:'→';position:absolute;right:-17px;top:-16px;background:var(--surface);color:var(--obj)}
.road-steps .num{font:600 24px var(--f-mono);color:var(--obj);display:block;margin-bottom:10px}
.road-steps b{display:block;margin-bottom:8px;font-size:16px}.road-steps small{display:block;font-size:13px;color:var(--muted)}
.table-map{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:20px 0 0}
.table-map .sheet{border:1px solid var(--line);border-top:3px solid var(--obj);background:var(--surface)}
.table-map .sheet h4{padding:10px 14px;background:var(--obj-soft)}
.table-map .sheet p{font-size:14px;line-height:1.7;margin:0;padding:9px 14px;border-top:1px solid var(--line);max-width:none}
.table-map .sheet p b{color:var(--muted);font-weight:500;margin-right:8px}
.definition-bus{position:relative;margin:0 25% 0;border-inline:1px solid var(--link);border-bottom:1px solid var(--link);height:24px}
.definition-bus::after{content:'↓';position:absolute;top:18px;left:calc(50% - 7px);color:var(--link);font-size:23px;background:var(--surface);line-height:1}
.executor{text-align:center;margin:28px auto 0;padding:14px;max-width:660px;border:1px solid var(--act);background:var(--act-soft);line-height:1.7}
.executor b{display:block}.executor small{display:block;font-size:13px;color:var(--muted)}
.consumers{display:flex;justify-content:space-around;gap:12px;margin:10px 0 0;padding:8px 0 0;font-size:14px;color:var(--act-ink)}
.answer-demo{border-left:3px solid var(--obj);padding:4px 0 4px 20px;margin:16px 0}
.answer-demo p{margin:8px 0;max-width:none}.answer-demo .question{font-size:17px;font-weight:600}
.answer-demo .answer{font:700 27px var(--f-display);color:var(--obj);margin:15px 0}
.answer-demo .evidence{display:flex;flex-wrap:wrap;gap:8px 20px;font-size:14px;color:var(--muted)}
@media(max-width:760px){
 .logic-flow{flex-direction:column;gap:6px}.logic-flow .arrow{transform:rotate(90deg);line-height:1.2}
 .shared-lines{grid-template-columns:1fr;gap:6px}.shared-lines .side{padding-top:0}
 .compare-ops{grid-template-columns:1fr;gap:24px}
 .two-routes{grid-template-columns:1fr;gap:8px}.two-routes .arrow{transform:rotate(90deg);line-height:1}.two-routes .route-label:not(:first-child){margin-top:16px}
 .runtime-map{grid-template-columns:1fr;grid-template-rows:none;gap:10px}
 .runtime-map .part,.runtime-map .edge{grid-column:1;grid-row:auto}.runtime-map .defs{margin:0;text-align:left}.runtime-map .defs::after{display:none}.runtime-map .edge{transform:rotate(90deg);line-height:1}
 .road-steps{grid-template-columns:1fr;gap:22px}.road-steps li{display:grid;grid-template-columns:40px 1fr;gap:0 10px}.road-steps .num{grid-row:1 / 3;margin:0}.road-steps b{margin:0 0 5px}.road-steps small{grid-column:2}.road-steps li:not(:last-child)::after{content:'↓';left:10px;right:auto;top:100%;font-size:19px}
 .table-map{grid-template-columns:1fr;gap:14px}.definition-bus{margin:0 49%;border-bottom:0;border-left:0}.consumers{flex-direction:column;text-align:center;gap:5px}
}
</style>''')

intro = '''<h2 id="why"><span class="n">引言</span>AI 为何难以进入生产</h2>
<p>研究员用 AI 写代码、读研报、整理纪要，<b>个人效率提升明显，团队整体提效却往往有限</b>。结果产出得更快了，背后的业务约定却未必一致，团队仍要花大量时间核对和返工。</p>
<figure class="fig" id="intro-flow">
<figcaption class="ttl">产出变快了，业务约定还没有对齐</figcaption>
<div class="logic-flow">
<div class="node"><b>个人产出更快</b>读研报 → 研究摘要<br>写代码 → 因子结果<br>整理纪要 → 事件记录</div>
<div class="arrow" aria-hidden="true">→</div>
<div class="node rule"><b>团队共同确认</b>说的是哪个对象？<br>按什么口径、哪个时点？<br>谁可以执行什么操作？</div>
<div class="arrow" aria-hidden="true">→</div>
<div class="node gap"><b>未统一时的情况</b>复权方式不一致<br>观察日期不一致<br>利润口径不一致<br>操作权限不明确</div>
</div>
<p class="cap">AI 能生成代码和分析，却无法凭空知道团队未明确的业务约定。结果需要重新核对、改写和重算，个人省下的时间又消耗在团队协作中。</p>
</figure>
<p>AI 很聪明，但不知道团队研发的具体规范。生成式模型具有随机性，举个例子，问它“苹果今天涨了多少”，它大多数时候回答苹果公司的股价，偶尔回答苹果期货，甚至 iPhone 的价格。</p>
<p>本体把这些不同对象及其别名、属性和关系写清楚，让程序先确认问的是哪一个、该取哪类价格；仍有歧义时先澄清，再查询。</p>
<p class="remember"><span>要点</span>先认清业务里有什么，再说清可以对它做什么，AI 才有明确的工作对象与执行边界。</p>

'''
out = out.replace(between(out, '<h2 id="why">', '<h2 id="what">'), intro)
research_case = between(out, '<h3>从一个问题说起</h3>', '<h3>地图上有五种东西</h3>')
out = out.replace(research_case, '')
research_case = change(research_case, '<h3>从一个问题说起</h3>', '<h3>投研中也有类似场景</h3>')
out = change(out, '<p>本体把这些不同对象及其别名、属性和关系写清楚，让程序先确认问的是哪一个、该取哪类价格；仍有歧义时先澄清，再查询。</p>', research_case.rstrip())

comparison_start = out.index('<p>简单区分：')
comparison_end = out.index('<details class="tech"><summary>延伸：金融业', comparison_start)
out = out[:comparison_start] + '''<p>本体像地图的图例，规定对象的种类、关系和规则；知识图谱像按图例画出的地图，记录具体对象及其联系。</p>
<h3>本体怎样与数据库、代码配合</h3>
<p>数据库负责存储和查询，代码负责执行逻辑。本体把“数据在业务里代表什么、彼此有什么关系、可以对它做什么”组织成共同定义，供不同程序使用。<b>省下的是各个应用反复解释业务、对接口径的工作</b>，前提是它们真正接入这套定义。已有系统如果已经做到这些，可以直接沿用。</p>
''' + out[comparison_end:]

fibo = between(original, '<h3>金融业已有的公共本体：FIBO</h3>', '<h3>写下来以后，程序能多做什么</h3>')
fibo = change(fibo, '2008 年金融危机时，监管发现各家机构对同一种合同、同一个交易对手叫法不同，风险数据汇总不起来。后来行业一起编了一套共同定义，叫 FIBO（金融业务本体），免费公开。看它怎么定义普通股：', '2008 年金融危机凸显了金融机构共同词汇不足的问题：对合同、交易对手和金融工具的含义理解不同，数据就难以汇总和比较。一批从事数据治理的人推动形成共同定义，逐步发展为 FIBO（Financial Industry Business Ontology，金融业务本体），公开供行业使用。<a href="https://spec.edmcouncil.org/fibo/page/community" target="_blank" rel="noopener">FIBO 社区</a>也将这一背景作为其发展的起点。看它怎么定义普通股：')
fibo = change(fibo, '上层规定了金融工具要有发行人和计价货币，下层的普通股就不用重复写。', '上层适用的定义可以被下层复用：确认某证券是普通股，就能沿着分类知道它也是权益工具、证券和金融工具，不必每次重复标注。发行人、币种等信息也可以按适用的概念定义来组织。')
fibo_start = out.index('<details class="tech"><summary>延伸：金融业')
fibo_end = out.index('<h3>写下来以后，程序能多做什么</h3>', fibo_start)
out = out[:fibo_start] + fibo + out[fibo_end:]
out = out.replace(between(out, '<h3>写下来以后，程序能多做什么</h3>', '<details class="tech"><summary>学术定义</summary>'), '''<h3>写下来以后，程序能多做什么</h3>
<p>回到手机供应链：已记录<b>丁材料供货给乙声学，乙声学供货给甲手机</b>。把业务定义交给程序执行，可以围绕同一组对象做三件事：</p>
<figure class="fig" id="reason-query">
<figcaption class="ttl">同一条供应链：查错、查关系、按规则推导</figcaption>
<div class="tbl" style="--tmin:620px"><table>
<thead><tr><th>能做什么</th><th>程序依据什么</th><th>得到什么</th></tr></thead>
<tbody>
<tr><td><b>查错</b></td><td>规定供应关系两端都必须是公司；“研发部”已登记为部门</td><td>将“研发部”填入供应公司位置时，校验程序拦下这条记录</td></tr>
<tr><td><b>查关系</b></td><td>已记录丁 → 乙、乙 → 甲，箭头表示向对方供货</td><td>问“丁如何与甲相连”，返回已有路径：<b>丁 → 乙 → 甲</b></td></tr>
<tr><td><b>按规则推导</b></td><td>在这个例子中，约定“供应商的供应商，归为二级供应商”</td><td>依据这条规则，将丁归为<b>甲的二级供应商</b>，无需再手工登记这项分类</td></tr>
</tbody></table></div>
<p class="cap">查关系找出已有联系；按规则推导进一步给出业务分类。两者可以配合。二级供应商不等于直接供应商，也不能仅凭这条路径断言甲砍单会让丁受损。</p>
</figure>
<p>关键是<b>业务定义写清楚，并由程序执行</b>：哪些记录合规、对象怎样相连、满足什么条件可以得到什么结论，都有明确依据。</p>
''')

out = change(out, '<h2 id="op"><span class="n">02</span>动词：怎么算、怎么做</h2>', '<h2 id="op"><span class="n">02</span>动词：Palantir 的操作化本体</h2>')
op_start = out.index('<h2 id="op">')
table_start = out.index('<div class="tbl"', op_start)
out = out[:out.index('<p>', op_start)] + '''<p>Palantir 是一家以数据整合和知识工程为基础的软件公司，早期服务于美国国防与情报机构，随后将相关能力拓展到企业业务。</p>
<p>本体这个词近来被频繁提起，很大程度上是因为 Palantir。它的核心产品叫 <a class="pl" href="https://www.palantir.com/platforms/ontology/" target="_blank" rel="noopener">Ontology</a>。在大模型出现以前，它已经为政府、国防和企业客户做了一件事：把业务写成<b>对象、关系和动作</b>。比如有哪些设备，分别属于哪个单位，谁有权调度，调度以后要记录什么。大模型出现以后，Agent 可以按这套定义工作，比较快地接入客户的真实流程。</p>
<p>因此，这里所说的本体<b>不是某个软件功能，而是一种方法</b>：先把业务写清楚，再让 AI 进来工作。具体写成什么形式，取决于业务规模，见 05 节。</p>
<h3>从描述业务，到支持业务运行</h3>
<p>前面讲的都是<b>名词</b>，也就是业务里有什么。把对象和关系写清楚后，我们能围绕它们查询、回答；要进入实际业务，还要把<b>动词</b>写进去：能做什么操作，谁能做，做完以后记下什么。</p>
<p>Palantir 把这套连接数据、逻辑与操作的做法称为<b>操作化本体（Operational Ontology）</b>。可以把“操作化”理解为：从描述业务，走到支持业务运行。<a class="pl" href="https://www.palantir.com/platforms/foundry/" target="_blank" rel="noopener">Foundry 产品页</a>用三个层面说明它：</p>
''' + out[table_start:]
official = between(out, '<details class="tech"><summary>术语与官方来源</summary>', '</details>') + '</details>'
out = out.replace(official, '')
out = change(out, '<h3>先分清两种动词</h3>', '''<p class="guide">术语对应：Semantic（语义）描述对象与关系；Kinetic（动能）连接逻辑与操作；Dynamic（动态）支持情景比较。<a class="pl" href="https://www.palantir.com/docs/foundry/ontology/overview-ontology-scenario" target="_blank" rel="noopener">Scenarios</a> 用隔离的情景承载假设变化。下面按投研里的具体工作来理解。</p>
<h3>先分清两种动词</h3>''')
out = change(out, '<p>后面的白酒案例演示第一种；下面的因子入库演示第二种。它们都在同一张业务地图上工作。</p>', '<p>后面的白酒案例演示第一种；下面的因子入库演示第二种。它们都在同一张业务地图上工作。这里按业务效果区分：<a class="pl" href="https://www.palantir.com/docs/foundry/functions/overview" target="_blank" rel="noopener">Function</a> 是计算逻辑，实际也可为 <a class="pl" href="https://www.palantir.com/docs/foundry/action-types/overview" target="_blank" rel="noopener">Action</a> 提供写入逻辑；Action 把操作及其条件、权限和状态变化组织起来。</p>')

palantir_intro = between(out, '<p>Palantir 是一家以数据整合', '<h3>从描述业务，到支持业务运行</h3>')
out = out.replace(palantir_intro, '')
out = change(out, '<h3>先分清两种动词</h3>', '<details class="tech"><summary>延伸：Palantir 怎样把本体用于业务</summary>\n' + palantir_intro + '</details>\n<h3>先分清两种动词</h3>')

memory_old = between(out, '<h3>AI 时代这件事更严重', '<h2 id="demo">')
memory_chart = between(memory_old, '<div class="barset"', '</figure>')
third = memory_chart.index('<div class="brow" tabindex="0" data-tip="真实知识截止后')
axis = memory_chart.index('<div class="brow ax"', third)
memory_chart = memory_chart[:third] + memory_chart[axis:]
memory_chart = memory_chart[:memory_chart.index('  <p class="cap">')]
memory_chart = memory_chart.replace('截断日之前', '2010 年及以前').replace('截断日之后', '2011—2023 年').replace('已指令忽略', '仍在模型训练期内')
memory = '''<h3>AI 时代还多一层：模型可能记得“当时的未来”</h3>
<p>前面防的是数据拿错版本。但大模型训练时，可能已经读过我们要复盘的那一天之后的事情。让它“站在过去回答”，并不能保证它只使用当时的信息。</p>
<figure class="fig"><figcaption class="ttl">把知识截止日写成 2010 年，未必能隔开后来信息</figcaption>''' + memory_chart + '''<p class="cap">预印本 <a href="https://arxiv.org/html/2504.14765v1#S4.SS6" target="_blank" rel="noopener">The Memorization Problem（v1，表 6）</a> 中，仅在系统提示设定 2010 年截止日的一组 GPT-4o 实验：GDP 增速相对 2.5% 阈值的方向准确率，在截止日前为 97.59%，之后为 98.00%（后段 50 个作答样本）。这是特定实验，其他提示方式的准确率与拒答数不同；它说明提示日期不足以证明历史信息已被隔离。</p></figure>
<h3>本体在这里做什么：把“站在哪一天”变成取数规则</h3>
<p>“请忽略未来信息”只是对模型的要求，模型仍可能凭训练记忆作答。本体把要求写到具体业务对象上：<b>财报记录报告期、披露日和版本，指数成分与供应关系记录有效期；查询必须带观察日。</b>这样，程序就知道该检查哪些时间、该返回哪一版数据。</p>
<figure class="fig" id="memory-boundary"><figcaption class="ttl">历史事实从哪里来：按定义取数，再交给 Agent</figcaption>
<div class="logic-flow"><div class="node"><b>本体定义规则</b>业绩属于哪一期<br>哪天披露、何时有效</div><div class="arrow" aria-hidden="true">→</div><div class="node rule"><b>运行层执行</b>按观察日筛选<br>返回当时可见的版本</div><div class="arrow" aria-hidden="true">→</div><div class="node action"><b>Agent 使用结果</b>依据明细组织回答<br>缺失就说明缺失</div></div>
<p class="cap">例如，站在财报修订前取数，程序返回当时披露的原版；后来修订的数字不进入这次工具结果。</p></figure>
<p>本体的用处，是让“当时可见”成为多个工具共同遵守的业务定义，<b>把历史取数从模型回忆，转成有日期、有版本、有依据的查询</b>。提示词告诉 Agent 怎样使用工具，程序负责真正执行时间筛选，答案中的数字再与返回明细核对。</p>
<p>这能约束取数和引用的依据，但不会清除模型记忆；若让模型作历史投资判断，仍需另外检验记忆泄漏。</p>
<p class="remember"><span>要点</span>时间要求写进本体，筛选交给程序，Agent 根据当时可见的数据回答。下面用白酒取数把这条路径走一遍。</p>

'''
out = out.replace(memory_old, memory)

replay_old = between(out, '<details class="tech"><summary>展开技术回放', '<p>最终返回的明细：</p>')
tool_tables = between(replay_old, '<div class="tbl" style="--tmin:620px">', '<p>第 4、5 步')
tool_tables = tool_tables.replace('在定义里新增一个指标，清单自动多一项。', '在现有数据结构与取数逻辑支持的范围内，新增指标定义可以进入清单；新增计算逻辑仍需实现。')
tool_tables = tool_tables.replace('接上本体以后，模型的实际调用过程如下：', '下面把已保存运行记录中的主要调用整理为五步。认指数和认行业各调用一次，所以是四种工具、五个主要调用：')
replay = '''<h3 id="runtime-replay">技术回放：架构、工具调用与查询条件</h3>
<h4>先分清四个角色</h4>
<figure class="fig" id="runtime-map"><figcaption class="ttl">本体同时为 Agent 提供业务上下文，为运行层提供执行依据</figcaption>
<div class="runtime-map">
<div class="part defs"><b>本体定义</b>规则与工具说明 → Agent<br>对象、口径、数据映射 → 运行层</div>
<div class="part agent"><b>Agent</b>读取规则与工具说明<br>理解问题、选择工具、填写参数<br>阅读结果、组织回答</div>
<div class="edge a" aria-label="请求与返回">⇄</div>
<div class="part run"><b>运行层：普通程序</b>按定义识别对象、筛选记录<br>检查时间、选择版本、加总<br>返回明细与条件，记录调用</div>
<div class="edge b" aria-label="读取数据">←</div>
<div class="part data"><b>本地数据快照</b>聚源下载的指数成分<br>行业归属<br>财报历史版本</div>
</div>
<p class="cap">本例开放的是只读工具，没有数据库直连工具和写入动作。运行层在本地数据快照上筛选，返回所用条件说明；并非由模型临时写 SQL 执行。</p>
</figure>
<p><b>调用前，先把本体相关信息交给 Agent。</b>本例将本体规则写入系统提示，并由定义生成工具说明、可选指标和参数要求。Agent 因而知道要先认对象、再查口径，取数必须带观察日；具体对象与完整指标定义，再通过工具查询获得。</p>
<p>完整过程是：<b>加载本体规则与工具说明 → Agent 理解问题、选择工具和参数 → 运行层读取本体定义，查询或计算 → 返回对象、口径或数据明细 → Agent 据此继续调用，最后组织回答。</b></p>
<p>例如，Agent 先通过工具确认“净利润”的含义，拿到指标定义后，再带上指标标识、报告期和观察日请求取数。运行层按同一份定义选择字段和版本、执行计算。本体既帮助 Agent 理解业务，也为程序执行提供依据。</p>
<h4>四种工具，怎样接成这道题</h4>
''' + tool_tables + '''<h4>筛名单时，程序查的是什么</h4>
<div class="logic-flow"><div class="node"><b>观察日有效的指数成分</b>沪深300：300 只<small>纳入日 ≤ 2021-01-04<br>调出日为空，或晚于观察日</small></div><div class="arrow" aria-hidden="true">∩</div><div class="node rule"><b>观察日有效的白酒归属</b>申万分类：18 只<small>聚源标准 38<br>按归属记录的起止时间筛选</small></div><div class="arrow" aria-hidden="true">→</div><div class="node action"><b>共同的公司</b>8 家<small>用公司标识对齐，再返回证券代码</small></div></div>
<p>行业名称同时识别“白酒”和“白酒Ⅲ”，再逐条检查有效期，不能把新旧名称对应的所有公司直接合并为历史名单。观察日是筛选条件的一部分。</p>
<h4>取利润时，哪些条件缺一不可</h4>
<div class="tbl" style="--tmin:580px"><table><thead><tr><th>检查项</th><th>本题怎么取</th><th>为什么要检查</th></tr></thead><tbody>
<tr><td>查谁</td><td>上一步筛出的 8 家</td><td>不能在这一步重新凭印象补公司</td></tr>
<tr><td>什么利润</td><td>合并报表中的归母净利润</td><td>母公司报表、含少数股东损益是其他口径</td></tr>
<tr><td>哪期业绩</td><td>报告期末 2019-12-31，年度累计</td><td>2019 年是业绩期间</td></tr>
<tr class="hl"><td>当时哪版可见</td><td>先剔除 2021-01-04 之后披露的版本，再取每家可见的最新一版</td><td>2021-01-04 是观察日，不能先取今天最新值</td></tr>
<tr><td>单位与加总</td><td>统一换成亿元，由程序加总、展示两位小数</td><td>避免单位混用，也不让模型心算合计</td></tr>
<tr><td>遇到缺失</td><td>列出缺失公司和原因，标记合计是否完整</td><td>缺失不能当作 0，也不能补上未来年报数</td></tr>
</tbody></table></div>
<p>程序返回的不只是合计，还包括<b>公司、数值、披露日、版本、采用的筛选条件</b>。可以沿着记录查回：是名单不同、口径不同，还是版本不同。最终回答也要与这份明细核对；工具不会替模型自动核实所有补充说明。</p>
'''
out = out.replace(replay_old, replay)
reproduce = between(out, '<details class="tech"><summary>复现方式</summary>', '</details>') + '</details>'
out = out.replace(reproduce, '')
out = out.replace('每个数带披露日、版本和生成的查询', '每个数带披露日、版本和筛选条件说明')
out = out.replace('本案例展示了数据、共享定义和取数工具配合的结果。', '本案例展示了数据、共享定义和取数工具配合的结果。4 次记录用于说明现象，不是准确率统计，也不能单独归因于本体。')

land_old = between(out, '<h2 id="land">', '<h2 id="end">')
land_tech = between(land_old, '<details class="tech" id="land-tech">', '<p class="remember">')
land = '''<h2 id="land"><span class="n">05</span>本体怎么落地：从刚才这道题倒着建</h2>
<p>刚才看的是“怎么用”。现在换到建设者一侧：为了让下一位研究员、另一个 Agent 也能这样回答，我们要提前准备什么？继续沿用白酒题。</p>
<h3>先定一个能验收的使用场景</h3>
<figure class="fig" id="customer-use"><figcaption class="ttl">建成后，研究员拿到什么</figcaption>
<div class="answer-demo"><p class="question">站在 2021-01-04，沪深300 白酒股 2019 年净利润合计多少？</p><p class="answer">8 家 · 769.37 亿元</p><div class="evidence"><span>看名单</span><span>看净利润口径</span><span>看每家披露日与版本</span><span>看缺失项</span></div><p>名称不清楚 → 先澄清　｜　当时没有数据 → 说明缺失</p></div>
<p class="cap">研究员在日常问答或研究工具中提问，得到结果和可核对的依据；业务定义与执行工具在后台配合完成取数。</p></figure>

<h3>五步建设，每一步都留下可检查的结果</h3>
<figure class="fig" id="build-route"><figcaption class="ttl">从一道题，做到一个可用的工具</figcaption>
<ol class="road-steps">
<li><span class="num">1</span><b>定问题</b><small>选常用、常答不一致的题<br>留下人工核对的名单与依据</small></li>
<li><span class="num">2</span><b>拆名词</b><small>认公司、证券、指数、行业<br>画出需要的关系</small></li>
<li><span class="num">3</span><b>定口径</b><small>利润怎么算、时间怎么截<br>歧义和缺失怎么办</small></li>
<li><span class="num">4</span><b>接数据、做动词</b><small>映射现有数据<br>实现识别、筛选与取数</small></li>
<li><span class="num">5</span><b>验收、接入</b><small>用正常题与边界题核对<br>接到日常问答或研究入口</small></li>
</ol><p class="diagram-note">答不对时，沿调用记录回查：定义有没有歧义 → 数据是否缺失或错版 → 程序是否按定义执行。修正后，再跑同一组验收题。</p></figure>

<h3>四张表：把业务约定放到可维护的位置</h3>
<p>五步是建设顺序；四张表是过程中留下的内容。先填这道题需要的部分，用普通数据库或配置文件都可以。</p>
<figure class="fig" id="four-tables"><figcaption class="ttl">四类内容汇到运行层，再供多个入口使用</figcaption>
<div class="table-map">
<div class="sheet"><h4>实体主数据：究竟是谁</h4><p><b>对象</b>贵州茅台公司 / 600519.SH 证券</p><p><b>标识与对应</b>公司编号、证券代码、发行关系</p></div>
<div class="sheet"><h4>术语表：这句话是什么意思</h4><p><b>术语</b>“净利润”在本题默认指归母净利润</p><p><b>使用规则</b>登记别名；多种含义时澄清</p></div>
<div class="sheet"><h4>指标定义：数怎样取和算</h4><p><b>口径</b>合并报表 / 年度累计 / 单位亿元</p><p><b>数据映射</b>来源字段、版本选择、适用范围</p></div>
<div class="sheet"><h4>时间关系表：何时属于谁</h4><p><b>关系</b>证券属于指数 / 公司归入行业</p><p><b>时间与依据</b>有效起止、可知时间、来源</p></div>
</div><div class="definition-bus" aria-hidden="true"></div>
<div class="executor"><b>运行层把定义落实成动作</b>认对象 → 查口径 → 筛名单 → 取数、加总、返回依据<small>定义要有人维护；程序要实际读取并执行，四张表才进入工作流程。</small></div>
<div class="consumers"><span>↓ 研究员问答</span><span>↓ 因子计算脚本</span><span>↓ 审查 Agent</span></div>
<p class="cap">这是起步的整理方法，不是强制的四张物理数据表。若进入因子上线等写入流程，再补动作定义、角色权限、审批条件与操作记录。</p></figure>

<h3>谁来做，怎样交给 Agent</h3>
<div class="tbl" style="--tmin:530px"><table><thead><tr><th>角色</th><th>负责确认或交付什么</th></tr></thead><tbody>
<tr><td>业务负责人</td><td>确认对象、口径、例外情况与验收答案；决定哪些操作需要审批</td></tr>
<tr><td>技术 / 数据同事</td><td>映射数据来源，保留历史版本，实现工具与检查，接入现有工作入口</td></tr>
<tr><td>AI 辅助</td><td>从资料起草术语和关系、提出遗漏项；已确认的定义由人负责发布</td></tr>
</tbody></table></div>
<p>接入时，<b>将本体规则和工具说明提供给 Agent，运行层按同一套定义执行查询与计算</b>。白酒案例使用函数工具调用；MCP 也是提供这些工具的一种连接方式。仅把定义放进提示词，能帮助模型理解，但执行检查仍靠程序。</p>

<p>下一步先带来<b>一道高频问题、一份人工核对的答案、相关数据样本，以及能拍板口径的人</b>。先把这个环节做成可复用的工具，再扩到相邻问题。投资观点与研究假设仍可不同，不必一次统一全部研究流程。</p>
'''
land += land_tech + '<p class="remember"><span>要点</span>选问题 → 留下定义 → 做成工具 → 用题目验收 → 接入日常工作，并明确谁维护。</p>\n\n'
out = out.replace(land_old, land)

out = change(out, '负责把名称换成代码、按定义生成查询、检查日期和参数、记录日志。', '负责把名称换成代码、按定义筛选数据、检查日期和参数、记录日志。')
out = change(out, '短期内最现实的是个人和小组层面。公司级需要管理层推动，还要有懂业务的人牵头。Palantir 在金融业公开的案例主要是反洗钱、核保和客户运营，投研案例很少。', '可以先从有明确口径的取数环节做起。能否扩到公司层面，要看数据可用性、业务负责人、系统接入和维护机制，不能只看模型是否能回答。')
out = change(out, '数据通过只读接口下载到本地，模型使用 DeepSeek（deepseek-v4-flash），每一步结果都保存了下来，可以复现', '数据采用 2026-11-12 下载的本地快照，模型使用 DeepSeek（deepseek-v4-flash），保存了工具调用与结果记录')
out = change(out, '<p class="lede">AI 能帮一个人更快地完成任务。要让团队共同使用，还得说清：我们说的是同一个对象吗，按同一个口径算吗，谁可以改什么？本体把这些业务约定写成共享定义，再由程序执行。</p>', '<p class="lede">AI 让个人提效明显，团队整体提效却往往有限：产出变快了，口径核对、时间对齐和审批衔接仍需要反复处理。本体把这些业务约定写成共享定义，再由程序执行。</p>')
out = change(out, '这里的“看不到”只指<b>本接口尚无当时可用的正式年报数</b>，不能说市场没有任何信息。经营公告、快报和正式年报是不同对象，需要分别登记。', '本接口仅覆盖正式利润表，返回缺失表示<b>观察日尚无可用的正式年报数</b>。经营公告、快报可能提供其他信息，需要作为不同对象分别登记。')
out = change(out, '04 节的实测取自聚源数据，其中写入环节的供货关系和文档是虚构的，用甲、乙代称。', '04 节的公司名单与财报数据取自聚源本地快照；手机供应链、持仓和试算参数为虚构示例。')


# Keep presentation prose independent of speaking and editing instructions.
out = change(out, '前面防的是数据拿错版本。但大模型训练时，可能已经读过我们要复盘的那一天之后的事情。', '大模型训练时，可能已经读过历史复盘时点之后发生的事情。')
out = change(out, '前面讲的都是<b>名词</b>，也就是业务里有什么。把对象和关系写清楚后，我们能围绕它们查询、回答；要进入实际业务，还要把<b>动词</b>写进去：', '<b>名词</b>描述业务对象与关系，<b>动词</b>定义业务操作：')
out = change(out, '下面按投研里的具体工作来理解。', '')
out = change(out, '后面的白酒案例演示第一种；下面的因子入库演示第二种。它们都在同一张业务地图上工作。这里按业务效果区分：', '白酒取数属于只读计算，因子入库涉及状态变更。')
out = change(out, '这里把“因子入库”限定为', '“因子入库”指')
out = change(out, '这里让 Agent 只能提议，是本例的权限设计。', '')
out = change(out, '刚才我们会算影响、也知道谁能批准。但还缺一个输入：<b>站在哪一天算？</b>', '取数和推演都需要明确<b>观察日</b>。')
out = change(out, '这就是时点（point-in-time，PIT）为什么重要。', '时点（point-in-time，PIT）限定了研究可使用的信息范围。')
out = change(out, '下面固定砍单幅度和持仓，只换地图版本，看答案如何改变。', '砍单幅度和持仓相同时，关系的时间版本仍会影响计算结果。')
out = change(out, '回到前文的砍单问题。下面是一个虚构的小世界：', '手机砍单情景（虚构数据）：')
out = change(out, '本体在这里做什么：把“站在哪一天”变成取数规则', '本体把观察日要求变成取数规则')
out = change(out, '下面用白酒取数把这条路径走一遍。', '')
out = change(out, '下面只看取数这个环节。', '')
out = change(out, '把前面的地图和动作缩小到一个能验算的问题。', '')
out = change(out, '先看它们各自需要哪些约定：', '相应的业务约定包括：')
out = change(out, '下面把已保存运行记录中的主要调用整理为五步。', '运行记录包含五个主要调用。')
out = change(out, '本体怎么落地：从刚才这道题倒着建', '本体怎么落地：从白酒取数起步')
out = change(out, '刚才看的是“怎么用”。现在换到建设者一侧：为了让下一位研究员、另一个 Agent 也能这样回答，我们要提前准备什么？继续沿用白酒题。', '白酒取数工具的建设，需要明确业务定义、连接数据，并实现供研究员和 Agent 共用的查询与计算能力。')
out = change(out, '下面的示例分别展示定义的保存、提示注入、推理与校验。', '实现示例涵盖定义保存、提示注入、推理与校验。')
out = change(out, '下面七个问题差别只在走哪条路、结果用在哪。', '七类投研问题对应不同的关系路径与使用场景。')
out = change(out, '金融业的现状要说清楚。', '')

DST.write_text(out, encoding='utf-8')
print(f'已生成 {DST.name}（{len(out)} 字符）')
