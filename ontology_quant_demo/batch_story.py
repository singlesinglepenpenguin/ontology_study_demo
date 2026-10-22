"""第 05、06 章：可复用方法、批量数据、工具响应与按需追查。"""
import base64
import json
from html import escape

from roadshow_editor import ROOT, table as _table, chapter


def table(headers, rows):
    return _table(headers, [[str(value) for value in row] for row in rows])


def output(data, key, title):
    from html import escape
    return '<details><summary>' + title + '</summary><pre data-story-output="' + key + '"><code>' + escape(data[key]) + '</code></pre></details>'


def report_shot(step, caption):
    encoded=base64.b64encode((ROOT/'outputs/screenshots'/('research-'+step+'.png')).read_bytes()).decode('ascii')
    return '<figure class="fig walkthrough-shot"><img data-walkthrough-shot="'+step+'" src="data:image/png;base64,'+encoded+'" alt="'+caption+'" style="display:block;width:100%;height:auto;border-radius:8px" loading="lazy"><figcaption class="cap">'+caption+'</figcaption></figure>'


def ui_shot(name, caption):
    encoded=base64.b64encode((ROOT/'outputs/screenshots'/('ai-'+name+'.png')).read_bytes()).decode('ascii')
    return '<figure class="fig"><img data-quant-ui-shot="'+name+'" src="data:image/png;base64,'+encoded+'" alt="'+caption+'" style="display:block;width:100%;height:auto;border-radius:8px" loading="lazy"><figcaption class="cap">'+caption+'</figcaption></figure>'


def demo_chapter(data):
    batch = data['batch']
    c = '''<h3>确定边界：本体、数据与工具的分工</h3>
<p>构建范围由三个问题确定：登记了哪些指标及实现？按什么配置和输入计算？结果变化时，能否追查数据、事件与版本？下面沿 RSTR 的同一项研究，把模型、数据与实际页面放在一起。</p>
<p>真正的量化研究会处理大量股票和多年时间序列。本体在这里沉淀统一口径、数据引用与业务关系；批量数据留在数值表中，由程序处理。研究员或 LLM 通过工具取得需要的汇总和证据。</p>'''
    c += '<p>前面的总图说明类型和关系；图中有“因子结果”这一类型，不代表必须把所有股票、所有日期的结果都物化成图节点。原 RES-1 等只是用于解释关联与历史复现的小量样本。</p>'
    c += table(['内容','本例的处理方式'],[
        ('RSTR 的含义、公式、窗口、复权方式、函数版本','在本体及关联配置中统一登记；两套实现供整个研究池共用'),
        ('行情表在哪里、字段是什么、如何引用版本','目录登记数据表、观测日期字段、频率和输入快照 M1'),
        ('多年、多股票的行情与因子值','保存在 ClickHouse 数值表中，通过工具查询，不逐值写入图谱'),
        ('分红等相关事件','事件数据按证券、日期关联；程序查询窗口内事件并处理复权'),
        ('重要研究用了什么、得到了什么','保存股票池、日期范围、实现与配置、输入快照和结果表引用'),
    ])
    c += '''<p><b>计算实现不属于某一只股票。</b><code>RSTR_JY</code> 表示一套可复用的方法，StockA 是计算时传入的证券。可以用同一配置计算整个股票池，不需要为每只股票重新建一份 RSTR_JY。</p>
<h4>指标背景与本例边界</h4>
<p>RSTR 承接动量研究的背景，用历史收益信息描述证券过去一段时间的表现。本例采用“调整后末价 ÷ 调整后初价 − 1”的简化公式，不复刻 CNE6 RSTR。每个窗口包含 13 个月度点，跨 12 个月间隔。JY、TS 是模拟配置标签，两套实现共用输入和公式，通过不同复权方式产生可解释的差异。</p>
<h3>定义类与关系，登记配置和数据引用</h3>
<div class="callout"><b>研究问题：</b>按统一 RSTR 口径，计算指定股票池最近五年的月度动量，比较不同复权配置的结果。</div>
<p>本次演示把“指定股票池”明确为固定的 240 只模拟股票；结果范围为 2020 年 6 月至 2025 年 5 月，共 60 个月。额外准备前 12 个月作为计算窗口，因此实际输入覆盖 2019 年 6 月至 2025 年 5 月，共 72 个月。</p>'''
    c += table(['目录里登记的内容','本次找到的依据'],[
        ('指标与实现','RSTR ← implements ← RSTR_JY / RSTR_TS'),
        ('两套共用配置','RSTR_JY / C1：等比复权；RSTR_TS / C1：等差复权'),
        ('计算工具','simple_momentum_v1；12 个月间隔，需要 13 个连续月度点'),
        ('输入数据引用','MonthlyPrices → market_price；CorporateEvents → corporate_event；完整快照 M1'),
        ('股票池与结果引用','ResearchPool → universe_member；BatchFactorValues → factor_value'),
    ])
    c += '<h4>本体文件与数据如何落地</h4><p>复用 fibo_subset.ttl 的金融概念，在 quant_ext.ttl 和 research_ext.ttl 定义本地类型与关系，再把实现、配置、数据表与函数入口写入 batch_catalog.ttl。RDFLib 读取这些 TTL，离线流程通过 HermiT 推理和 SHACL 校验，运行后保存 outputs/batch_catalog.ttl 作为可查询目录。</p>'
    c += '<p>批量数值使用 chDB 内嵌 ClickHouse，持久化到 .work/batch-study/。六张表分别保存 universe_member 股票池、market_price 行情、corporate_event 分红、implementation_config 配置、factor_value 结果与 research_run 运行引用。数据集节点用 storageTable 指向实际表，security_id、config_id、input_snapshot_id 和 run_id 连接研究依据。</p>'
    c += '<h4>把研究依据写成明确的对象与关系</h4>'
    c += table(['类','本例中的个体','登记的属性或关系'],[
        ('FactorDefinition','RSTR','指标含义；两套实现分别 implements RSTR'),
        ('FactorImplementation','RSTR_JY / RSTR_TS','calculationTool → SimpleMomentumTool；所有股票共用'),
        ('ImplementationConfiguration','BatchC1JY / BatchC1TS','configurationOf → 对应实现；各自的 C1、复权方式和函数版本'),
        ('Dataset','MonthlyPrices / CorporateEvents / BatchFactorValues','storageTable、字段约定、频率及输入快照引用'),
        ('SecurityUniverse','ResearchPool','股票池目录与成员表引用，不为每只股票复制方法'),
        ('CalculationTool','SimpleMomentumTool','entrypoint → simple_momentum_v1；requiresDataset → 价格和事件'),
        ('ResearchRun','BatchResearch','usesUniverse、usedConfiguration、inputSnapshotId、resultDataset'),
    ])
    c += '<h4>业务函数先实现，再登记为可调用能力</h4><p>Python 函数 simple_momentum_v1(window, events, adjustment) 接收 13 个连续月度价格点、分红和复权方式，计算调整后末价除以初价再减一。SimpleMomentumTool 在本体登记入口、窗口、输入和输出数据集；程序用允许列表 FUNCTIONS 将登记名称映射到实际函数。登记描述和可执行代码分别维护，并校验版本相符。</p>'
    c += '<p>本例用 SHACL 检查配置是否明确关联一个实现、是否填好配置编号、复权方式与函数版本；程序另外检查允许调用的函数、13 点窗口连续性和价格有效性。模型说明含义与关系，业务函数执行计算。</p>'
    c += ui_shot('ontology','图 5-1　量化应用中的实际目录：指标、配置、数据集、工具与研究记录相连；点击节点可查看定义。')
    c += report_shot('scope','图 5-2　整个研究池共用两套 C1，不为每只股票重新定义计算实现。')
    c += '''<div class="fig"><div class="flow"><span>本体：找到实现、配置、数据和工具</span><span>→ 程序：读取批量表并计算</span><span>→ 工具：返回汇总与少量样本</span><span>→ 追问：再查单只股票的依据</span></div><div class="cap">LLM 负责理解研究请求、调用工具和解释返回；不需要逐行阅读整个股票池的数据。</div></div>
<p>程序实际从目录读取配置与工具标识，经允许列表调用函数，按目录指定的数据表读取输入。两套实现都被明确指定用于比较；若用户只说“算 RSTR”而又没有登记默认实现，应先确认口径，不由 AI 猜测。</p>
<p>本章先核对程序和数据层；第 06 章再接入真实 AI 对话，由模型主动调用同一套目录、事件查询和计算工具。</p>'''
    c += output(data, 'research', '展开 StockA 的实际关系查询：研究员、证券与计算实现')
    c += '<h3>程序处理全量，返回汇总和差异样本</h3>'
    counts = batch['counts']
    c += f'<p>程序读取 <b>{counts["market_price"]:,} 条价格记录</b>，由两套共用配置产生 <b>{counts["factor_value"]:,} 条因子值</b>，并保存在数据表中。返回给调用方的是两行汇总、比较统计和 5 个差异样本，而不是全量数据。</p>'
    c += table(['实现 / 配置','股票数','结果月数','因子值条数','动量均值'],[
        (r['impl']+' / C1',r['securities'],r['months'],f"{r['observations']:,}",f"{r['mean_value']:.6%}") for r in batch['summary']])
    c += table(['差异样本','观测日期','等比结果','等差结果','等比 − 等差'],[
        (r['security_id'],r['observation_date'],f"{r['ratio_value']:.6%}",f"{r['diff_value']:.6%}",f"{r['difference_pp']:.6f} 个百分点") for r in batch['top_differences']])
    c += f'<p>共比较 {batch["comparison"]["compared_pairs"]:,} 对结果。工具汇总响应约 {batch["response_bytes"]:,} 字节，包含研究范围和版本引用，方便继续追查。这里的动量均值是描述统计，不是组合收益，也不代表策略有效。</p>'
    c += '''<p>本体里的“可复用方法”和数据表里的“批量数值”各司其职：整个池仍只有两套初始配置，不是 240 套，更不是每个月重新复制配置。标准因子值可以保存复用；临时试验也可以按需计算或缓存。</p>
<h3>追问单只股票，按需查输入与事件</h3>
<div class="callout"><b>继续追问：</b>StockA 在最后一个月的两套结果为什么不同？用了哪些价格，有没有需要处理的分红？</div>
<p>工具按 StockA、观测日期 2025-05-31 和输入快照 M1 查询，取出 2024-05-31—2025-05-31 的 13 个模拟月末价格点、窗口内分红，以及两套配置的计算值。其他股票的数据不进入这次返回。</p>'''
    # 汇总与证据截图跟随相应文字，合并原两章的重复讲解。
    marker='<h3>追问单只股票，按需查输入与事件</h3>'
    c=c.replace(marker,report_shot('compare','图 5-3　数值表处理全量数据，工具只返回汇总与差异样本。')+marker)
    evidence = batch['evidence']
    c += table(['证券 / 观测日期','实现 / 配置','完整输入快照','计算值'],[
        ('StockA / '+r['observation_date'],r['impl']+' / '+r['config_id'],r['input_snapshot_id'],f"{r['value']:.6%}") for r in evidence['values']])
    c += table(['核对内容','实际依据'],[
        ('窗口初价与末价','100 → 117.926854，两套配置使用同一份原始输入'),
        ('窗口内事件','2024-11-30：每股现金分红 5 元，对应原示例第 6 月'),
        ('差异解释','等比与等差复权产生不同的调整后初价，因此简单动量不同'),
    ])
    c += '<details><summary>展开 StockA 的 13 个模拟月末价格点</summary>'+table(['观测日期','原始价格','输入快照'],[(p['observation_date'],p['raw_close'],p['input_snapshot_id']) for p in evidence['prices']])+'</details>'
    c += output(data, 'calculation', '展开原单窗口实际输出：数值与本次 StockA 查询对齐')
    c += report_shot('signal','图 5-4　只取 StockA 的窗口与分红证据，沿用同一份模拟数据。')
    c += '''<p>这 13 点沿用原示例的模拟价格，现在明确赋予日历月末观测日期，不声称是真实交易日行情。分红记录说明计算需要处理公司行动；仅凭事件与证券相连，不能认定它导致价格涨跌。异常识别需要另外登记判断规则并调用分析工具，当前 Demo 实际处理的是窗口检查和现金分红复权。</p>
<h3>保留研究依据，配置变化后仍可复查</h3>
<p>一次重要研究保存运行记录即可连接研究依据：BATCH-001 引用 ResearchPool、60 个月结果范围、两套 C1、完整输入快照 M1 和结果表。28,800 条因子值继续存放在数值表中，不为每条结果建立图节点；需要解释某个样本时，再按证券、日期和版本查询。</p>
<h4>完整输入快照与末价版本不是同一层概念</h4>
<p>M1 覆盖本次批量研究的价格与事件输入。此前 V1 / V2 只演示 StockA 的窗口末价从 117.926854 修订为 119；不能把它们叫作完整历史快照。M1 中 StockA 的末价与 V1 对齐，两套结果分别对应原 RES-1 / RES-2。</p>
<p>原来的配置修订演示继续保留：viewer 修改被拒绝，researcher 将 RSTR_JY 的 C1 修订为 C2；旧版本保留。批量研究已固定引用 C1 / M1，后来出现 C2 或新数据，不会静默改写这次研究；若要采用新口径，应发起新运行。</p>'''
    c += output(data, 'actions', '展开原单窗口的配置操作与历史复现输出')
    c += '<details><summary>查看配置修订与研究记录的实际页面</summary>'+report_shot('revision','图 5-5　追加配置 C2，保留旧版本与操作记录。')+report_shot('replay','图 5-6　研究记录保存引用；旧时点仍可复现。')+'</details>'
    c += '<p>RES-1～5 是原单窗口的结果记录：RES-1 / 2 比较两套初始配置，RES-3 改用末价 V2，RES-4 再改用配置 C2，RES-5 回到历史 C1 / V1 复现 RES-1。它们不是五种算法，也不是要求把所有因子值逐条纳入本体。</p>'
    c += '<p class="model-note">本次五年批量结果是按运行时可知的固定 M1 重算历史月份，未模拟逐月当时的信息集、动态股票池或交易执行，不能称为无前视的策略回测。原单窗口另外演示配置及末价版本的按时点选择。</p>'
    return chapter('cases',5,'图谱构建示例','围绕同一项 RSTR 研究，把方法、配置、数据、事件和研究记录连接起来。',c)


def implementation(data):
    records = json.loads((ROOT / 'outputs/ai_dialogues.json').read_text())['records']
    record = next(r for r in records if r['title'] == '五年批量研究')
    c = '<h3>用现有 Agent 框架承接研究请求</h3>'
    c += '<p>第五章已经建立 RSTR 的定义、配置、数据引用和计算函数。本章只看一项任务：研究员用自然语言发起五年批量研究，Agent 找到统一口径，调用计算，并返回可核对的结果。</p>'
    c += '<p>本例直接复用 <code>ontopilot_supplier/ontopilot</code> 的框架。FastAPI 提供对话服务和 SSE 流式输出；LangChain 的 ChatOpenAI 适配 DeepSeek；LangGraph 的 StateGraph 编排模型节点与 ToolNode。共享 OntologyRuntime 负责查询与业务执行，SchemaRegistry、FunctionRegistry、PromptBuilder 以及审计组件继续沿用。</p>'
    c += '<div class="fig"><div class="flow"><span>研究问题 → FastAPI</span><span>LangGraph：模型节点 ↔ ToolNode</span><span>OntologyRuntime：权限、查询、函数注册</span><span>RDF 目录 / ClickHouse / Python 计算</span></div><div class="cap">工具结果以 ToolMessage 回到模型，模型决定继续查证还是形成回答；图执行事件转换为网页上的步骤与流式文字。</div></div>'
    c += '<h3>本体、数值和对话分别存在哪里</h3>'
    c += table(['内容', '实际位置', '如何使用'], [
        ('本体定义与研究目录', 'ontology/*.ttl、data/*.ttl；运行目录 outputs/batch_catalog.ttl', 'RDFLib 加载为 RDF 图；登记类型、关系、实现、配置、数据表和函数入口'),
        ('批量行情、事件与因子值', 'chDB 内嵌 ClickHouse；持久化目录 .work/batch-study/', 'Python 通过 chdb.session.Session 打开本地库，用 db.query 执行 SQL'),
        ('批量库六张表', 'universe_member、market_price、corporate_event、implementation_config、factor_value、research_run', '分别保存股票池、行情、分红、配置、结果与研究运行；库名为 batch_study'),
        ('输入快照文件', 'data/batch/market_price.csv、corporate_event.csv、manifest.json', '保存模拟价格、分红及 M1 快照的范围说明，教学入口据此生成或核对数据'),
        ('聊天历史与完整工具返回', 'SQLite：.work/quant-chat.sqlite', '网页重开对话时读取已保存的消息和工具实录'),
        ('业务函数审计', 'SQLite：.work/quant-agent-audit.sqlite', '共享 Runtime 记录调用身份、函数、参数与结果摘要，并返回 Trace'),
    ])
    c += '<p>例如本体中的 <code>MonthlyPrices</code> 以 <code>storageTable → batch_study.market_price</code> 指向实际行情表。图中保留定义和引用，全量数值留在 ClickHouse；证券、配置、输入快照和运行编号把两层连接起来。本机使用嵌入式 ClickHouse，无需远程数据库服务。</p>'
    c += '<h3>LLM 怎样获得因子本体：上下文与工具接口两路传入</h3>'
    c += '<p>每轮创建量化 Runtime 时，QuantTools 用 RDFLib 读取 <code>outputs/batch_catalog.ttl</code>，解析两套实现配置及数据表引用。量化适配器从图中提取类型、属性和关系，再将已登记业务函数的参数定义合并到共享 SchemaRegistry。</p>'
    c += '<ol class="steps"><li><b>组装本体上下文。</b>QuantContext（ContextBuilder 的量化适配）把对象定义、属性、关系、配置和数据引用整理为 JSON 文本；PromptBuilder 将它与角色、允许的函数和领域规则组合为 system 消息。</li><li><b>传入可调用的工具。</b>共享 create_tools 生成 object_query 和 call_function；LangChain 的 bind_tools 将工具名称、说明和 JSON 参数 schema 附到模型请求。call_function 的说明列出本轮登记的量化函数及参数。</li><li><b>通过本轮查询补充依据。</b>模型调用 get_factor_definition 等登记函数，取得公式、窗口、两套 C1、函数版本与快照引用。ToolNode 执行后将结构化结果作为 ToolMessage 加入 messages，再交给模型继续处理。</li></ol>'
    c += '<p>所以，LLM 获得的是应用整理后传入的本体上下文，以及本轮工具查询返回的事实。这里没有把整份 TTL 或全量行情直接作为模型输入；OWL 推理和 SHACL 校验在离线建模流程执行，在线 Agent 使用已生成的目录。</p>'
    payload = {
        'messages（节选）': [
            {'role': 'system', 'content': '[本体对象、属性与关系] 类型/属性/关系定义；[目录中的配置与数据引用] 两套 C1、数据集及表引用；[业务规则] 先查口径、范围和事件再计算'},
            {'role': 'user', 'content': record['question']},
        ],
        'tools（节选）': [{'type': 'function', 'function': {
            'name': 'call_function', 'description': '已登记量化函数及各自参数的说明',
            'parameters': {'type': 'object', 'properties': {
                'function_name': {'type': 'string'}, 'params': {'type': 'object'}},
                'required': ['function_name', 'params']}}}],
    }
    c += '<details><summary>模型请求里如何携带本体与工具：结构示意</summary><p>以下省略完整上下文和其他工具，仅展示实际采用的 messages / tools 两个通道；不是原始 HTTP 请求日志。</p><pre><code>' + escape(json.dumps(payload, ensure_ascii=False, indent=2)) + '</code></pre></details>'
    c += '<h3>发起五年批量研究：从问题到实际重算</h3>'
    c += '<div class="callout"><b>研究员：</b>' + escape(record['question']) + '</div>'
    c += ui_shot('research', '图 6-1　发起五年批量研究：Agent 依次查询口径、范围和事件，再计算并比较两套配置。')
    titles = dict(get_factor_definition='读取 RSTR 口径', get_research_scope='确定研究范围', query_events='核对输入区间事件', calculate_momentum='重算并比较')
    details = {
        'get_factor_definition': '13 点、12 个月窗口；两套 C1；复权方式、simple_momentum_v1 和数据引用',
        'get_research_scope': 'ResearchPool：240 只股票；60 个结果月份；额外预留 12 个月输入与固定可知时点',
        'query_events': '按生效日期和系统可知时间查询全池分红，确认按既有配置复权',
        'calculate_momentum': '实际重算 28,800 条值，逐值核对后返回汇总、14,400 对比较及 5 个差异样本',
    }
    c += table(['执行步骤', '经 call_function 调用的业务函数', '本轮返回的依据'], [
        (titles.get(t['tool'], t['tool']), t['tool'], details.get(t['tool'], '读取实际工具结果')) for t in record['tools']
    ])
    c += '<h4>一次函数调用，如何真正到达 ClickHouse</h4>'
    c += '<p>模型调用 <code>call_function</code>，其中 <code>function_name</code> 为 <code>calculate_momentum</code>，<code>params</code> 指定 RSTR、ResearchPool 和结果日期。ToolNode 调用共享工具，OntologyRuntime 先做角色检查，再由 FunctionRegistry 分派到量化函数。函数依据目录定位数据表，通过 chDB 查询价格与分红；compute_values 再按配置调用 Python 的 <code>simple_momentum_v1(window, events, adjustment)</code>，完成窗口复权和动量计算。</p>'
    c += '<p>三层各有职责：本体中的 SimpleMomentumTool 登记计算入口和数据依赖；Python 函数实现公式；Agent 的 call_function 暴露已注册业务能力。函数接口由开发者定义并注册，程序检查允许的入口与参数；模型负责选择和组织调用。</p>'
    calc = next(t['result'] for t in record['tools'] if t['tool'] == 'calculate_momentum')
    c += table(['实现', '股票数', '结果月份', '动量均值'], [
        (r['impl'], r['securities'], r['months'], f"{r['mean_value']:.6%}") for r in calc['summary']
    ])
    c += '<p>量化入口要求模型每轮先调用工具；服务端另检查本轮是否取得口径、范围和全输入区间事件。重算与已保存结果一致后复用数值表汇总，避免每轮重复写入全量结果。模型接收汇总与少量差异样本，再形成解释；完整数值不进入对话上下文。</p>'
    c += '<details><summary>展开这次研究的真实 AI 回答</summary><pre data-ai-answer="' + escape(record['title']) + '"><code>' + escape(record['answer']) + '</code></pre></details>'
    c += '<p class="model-note">数据全部为模拟，RSTR 在本例中使用简化价格比；固定 M1 快照上的五年重算不等同于逐月恢复历史信息集的策略回测，动量均值也不等于组合收益。</p>'
    return chapter('build', 6, 'AI 对话示例', '以五年批量研究串起共享 Agent、本体上下文、业务工具与 ClickHouse 数据层。', c)
