# 本体论与量化研究：可运行 Demo

## 第6站真实案例：解禁不等于减持

打开本地服务的 `/cases/unlock`（默认教学服务为 `http://127.0.0.1:8012/cases/unlock`）。使用凌云光、天岳先进两份真实公告及只读下载的聚源解禁汇总、股东明细，程序核对公告后重新加总股数、计算占总股本比例。

- 观察日2025-07-04：两项已收录安排，占比分别48.5442%、30.0906%。切到2025-06-30：只显示本例已经披露的凌云光公告。
- “看计算与公告依据”展示股东、公式、分母与公告页码；PDF已下载到本机，可离线核对。
- “试算预计卖出量”真实调用后端并被拒绝。解禁公告不能替代减持计划或实际成交，未知不填零。
- 固定两家公司、两份公告，不是全市场日历。当前聚源记录用原始公告逐项复核，不代表完整历史数据版本重放；此前其他公告和承诺履行未在本例核验。

从本目录运行 `.venv/bin/python -m unlock_case.prepare_data` 复用或下载真实输入，`.venv/bin/python -m unlock_case.runtime --as-of 2025-07-04` 直接计算；网页与Agent使用同一实现。Agent已登记 `get_unlock_case_contract` 和 `query_unlock_calendar`。可提问“运行第6站解禁案例，核对股东并计算占比，解释是否等于卖出量”。

数据抓取只沿用现有聚源只读连接，不修改线上数据或文件。`unlock_case/documents.json` 是人工对照原始公告录入的事实与页码；程序再验证PDF中的关键字段及聚源记录，不能将其描述成全自动文档理解。`contract.json` 保存对象、关系、指标及日期规则，运行层执行校验与计算。源教学《投研本体入门.html》不修改。

验证：`.venv/bin/python -m unittest test_unlock_case -v`，覆盖真实数据对账、披露日期、未知与零的区别、错误单位和重复记录、卖出量拦截、网页接口及共享Agent运行层分派。浏览器实点与真实模型调用记录仅保存在本地维护目录。

## 第8站真实数据因子扩展

现已补充 **真实 JY 数据 → 本体配方校验 → 因子构建 → 组合回测 → Agent 解释与证据追查**。真实案例使用聚源日行情和停牌状态，全部下载后在本地 Parquet 上计算；线上数据库只读，不创建回测数据库。

从本目录运行：

```bash
uv pip install --python .venv/bin/python -r requirements-factor-lab.txt
.venv/bin/python -m factor_lab.prepare_data  # 首次取数；本机已有完整快照则跳过
.venv/bin/python -m factor_lab --spec factor_lab/examples/momentum.json
.venv/bin/python -m factor_lab --spec factor_lab/examples/reversal.json
export all_proxy=http://127.0.0.1:7897
.venv/bin/python chat_app.py --port 8012
```

打开 http://127.0.0.1:8012 ，点击“构建动量并回测”。本机现有密钥沿用原 `.env`。本地计算不需要模型密钥或联网；首次在线取数依赖已经授权的交运 SDK 数据链路，换机器应配置自己的只读数据入口。

完整的使用、设计依据、数据链路、验收与课堂讲解见 [真实数据因子教学案例](factor_lab/README.md)。模型真实调用记录见 [factor_lab_agent.json](outputs/factor_lab_agent.json)。固定12只存续样本、当前版本后复权、交易近似和假设成本均写入每次研究报告；不能把教学回测当成全市场投资验证。

以下内容介绍原来的 **模拟 RSTR 路演示例**，它与新增真实数据案例使用独立输入和入口。

本体登记统一的 RSTR 方法、配置、数据引用和工具。程序对 240 只模拟股票计算五年月度动量，保存全量数值，只向调用方返回汇总和差异样本；追问 StockA 时，再取出它的 13 点窗口和分红依据。

所有证券、行情、事件和数据商标签均为模拟。公式为简单价格比，不复刻 CNE6 RSTR。离线计算无需 API Key；对话应用复用同仓库 `ontopilot_supplier/ontopilot` 的 Agent 框架，真实调用 DeepSeek 和本地业务工具，不连接 Palantir 或交易系统。

## 运行

从本目录执行：

```bash
bash run_factor_demo.sh
```

首次安装（macOS）：

```bash
brew install uv openjdk
uv venv -p 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
bash run_factor_demo.sh
```

HermiT 需要 Java。默认 `/opt/homebrew/opt/openjdk/bin/java`，其他路径通过 `JAVA_EXE` 指定。安装后运行无需联网、Docker 或远程 ClickHouse。

## Agent 架构

量化侧直接导入 `../ontopilot_supplier/ontopilot`，保留仓库的两个目录即可使用：

- 共享 `agent.create_agent_graph`（LangGraph StateGraph / ToolNode）、`llm.create_llm_from_config`、`PromptBuilder`。
- 共享 `OntologyRuntime`、`SchemaRegistry`、`FunctionRegistry`、`PermissionEvaluator`、审计与 Trace，以及 `create_tools` 生成的 `object_query` / `call_function`。
- `quant_runtime.py` 提供 OWL 本体定义及 RDF 实例的 ObjectStore 适配、量化上下文和函数注册；元数据来自真实 TTL，数值由 chDB 接口查询本地持久化 ClickHouse。
- `quant_agent.py` 将共享图的事件转换成网页 SSE；量化入口不再手写 HTTP 模型请求和工具循环。
- 本机 Demo 角色由后端固定为 researcher，不是多人认证系统；只有只读查询和计算函数。

模型看到本体对象、属性、关系与配置上下文，以及本轮允许调用的业务函数描述。执行通过 `call_function(function_name, params)` 进入 Runtime，经过角色检查、函数注册和参数检查，再读 ClickHouse / 调用计算函数；每步保留审计和 Trace。六个量化函数均不允许任意 SQL 或任意代码。

这增加了对同仓库共享框架的显式依赖，不能只复制量化目录运行。离线研究入口仍无需模型接口。

## 启动 AI 对话

当前机器已配置好本机密钥。在本目录运行：

```bash
export all_proxy=http://127.0.0.1:7897
.venv/bin/python chat_app.py --port 8010
```

打开 http://127.0.0.1:8010 。界面包含研究对话、本体目录和数据核验；历史对话可编辑标题、删除和重新打开，回答与实际工具返回会保存。代理仅在本机需要时设置。

换一台机器时先运行离线入口生成数据，再把 `.env.example` 复制为 `.env`，填入自己的 `DEEPSEEK_API_KEY`。密钥仅由后端读取；不进入网页、模型回答、对话记录或示例文件。模型名可通过 `DEEPSEEK_MODEL` 配置。服务仅监听本机。

可以直接问：

1. 当前登记了哪些可计算因子？
2. RSTR 的计算方式是什么？说明窗口、复权配置和函数版本。
3. 按统一 RSTR 口径，计算指定股票池最近五年的月度动量，比较不同复权配置的结果。
4. 只看 StockA 在 2025-05-31 的结果，查询窗口内分红，解释它影响什么处理。

第三个问题会由模型主动调用：`get_factor_definition` → `get_research_scope` → `query_events` → `calculate_momentum`。计算前服务端检查本轮已取得口径、范围和事件依据；程序实际重算、逐值核对，一致时复用原数值表。不是仅从缓存取出一段预先写好的回答。

## 查看产出

- [实际运行报告](outputs/demo-report.html)：目录与共用配置 → 批量汇总 → StockA 追查 → 配置修订 → 研究记录。可以展开 StockA 的 13 个输入点，下方还有实际表行数和原单窗口的六张明细表。
- [路演介绍](../ontology-quant-roadshow.html)：第 5 章融合构建过程与实际截图，第 6 章展示真实 AI 对话及工具步骤。HTML 单文件可阅读，无需运行命令。
- [真实 AI 问答实录](outputs/ai_dialogues.json)：因子目录、计算口径、五年研究和 StockA 事件追查四组实际模型回答与工具返回。
- [汇总工具响应](outputs/agent_payload.json)：只有研究参数、两行统计、比较指标和五条差异样本，不包含全量行情或因子值。
- [批量结构化结果](outputs/batch_study.json)：表行数、配置、汇总、StockA 的按需证据查询结果。
- [本体目录与运行引用](outputs/batch_catalog.ttl)：数据集、工具、股票池、两套配置和研究记录；没有 28,800 个因子值节点。
- [完整输入快照目录](data/batch/)：价格、分红 CSV 与 manifest.json；用于核对输入的日期范围、记录数和快照含义。
- [全流程结构化结果](outputs/factor_story.json)：还保留推理、校验和原 StockA 单窗口版本演示。

## 分工与真实规模

| 层次 | 实际保存的内容 |
|---|---|
| 本体及目录 | RSTR、两套实现、各自 C1、12 个月窗口、复权、函数版本、数据表与工具引用 |
| 批量数据层 | 240 只模拟股票；72 个月输入，共 17,280 条价格；独立事件表 |
| 因子结果层 | 前 12 个月预热；2020-06—2025-05 共 60 个结果月份，两套配置合计 28,800 条因子值 |
| 汇总工具 | 比较 14,400 对结果，返回统计和差异最大的五个样本 |
| 单股票证据工具 | 按证券、日期、快照查询结果、13 点输入、窗口内分红及配置，并重算核对 |
| 研究记录 | 股票池、结果日期范围、两套配置、输入快照 M1、运行时点与结果表引用 |

StockA 是研究池成员，两套方法与其他股票共用。它的末 13 点沿用原 prices.csv，赋予 2024-05-31—2025-05-31 的模拟日历月末日期；第 6 月分红对应 2024-11-30。这是观测标签，不代表真实交易日价格。

## 查询工具

完整计算后，可在新进程运行以下查询，读取持久化数据库：

```bash
# 小型汇总响应，适合提供给研究人员或 LLM
.venv/bin/python batch_research.py --summary

# 追问 StockA，返回两套结果、配置、13 点输入和相关分红
.venv/bin/python batch_research.py --stock StockA --month 2025-05-31

# 另一只模拟股票，验证工具并非只支持 StockA
.venv/bin/python batch_research.py --stock SIM-002 --month 2024-05-31

# 原单窗口的五条结果与版本关系
.venv/bin/python research_workflow.py
```

可导入 `compare_implementations(db)` 和 `inspect_stock_window(db, security, month)` 作为工具。离线入口使用固定研究请求；对话入口由共享 LangGraph Agent 经 call_function 选择六个登记业务函数，五年批量计算仍限定本例范围。工具只执行登记和允许的函数，不执行图中的任意代码或模型编写的 SQL。

数据库分别持久化于 `.work/batch-study/` 和 `.work/factor-study/`。不要同时从多个进程打开同一路径。重新运行入口会重建这两个专用教学库的表，不操作其他数据库。

## 版本与边界

- **M1** 是批量价格与分红的完整输入快照；本地教学入口每次确定性重建，不是生产环境不可变快照服务。
- **V1 / V2** 是原 StockA 单窗口的末价版本。M1 的窗口末价与 V1 一致，得到 23.646896% / 24.133531%，与 RES-1 / RES-2 对齐；V2 末价为 119。
- **C1 / C2** 是实现各自的配置版本。原角色演示拒绝 viewer，允许 researcher 追加 JY C2；批量研究固定使用两套 C1，既有运行引用不自动更新为 C2。
- 批量五年结果按运行时可知的 M1 重算历史月份，没有逐月模拟当时的信息集或动态股票池，不是策略回测。动量均值不等于组合收益。
- 单窗口演示另外保留按可知时点选择配置和末价版本、旧时点重放、OWL / SHACL 校验和函数级角色规则。没有登录认证、多人审批或交易下单。
- 对话历史由本机浏览器 cookie 隔离，不是多人账号认证。对话与工具实录存于 `.work/quant-chat.sqlite`，量化数值仍在 ClickHouse。
- 分红事件用于复权处理，不自动证明市场价格涨跌的原因。其他异常检测或停牌处理需要额外规则与工具，当前没有实现。
- 公司、证券、工具、数据集等扩展均为本地建模；FIBO 取词及范围见 `fibo/VERSION.txt`，文献在上一级 sources.md。

## 验证

从仓库根目录运行 `ontology_quant_demo/.venv/bin/python -m unittest ontology_quant_demo/test_quant_agent.py -v`。离线集成测试验证共享模块来源、权限、前置证据检查、LangGraph 工具分派和 ClickHouse 实际重算；不调用外部模型。

## 看代码

| 文件 | 职责 |
|---|---|
| factor_story_run.py | 主入口：推理、校验、原单窗口与新批量研究，生成统一结果及报告 |
| batch_research.py | 生成完整模拟输入；从本体解析配置和工具；批量计算、SQL 汇总、单股票证据查询 |
| data/batch_catalog.ttl | 共享配置、数据集与股票池引用、函数和查询工具目录 |
| ontology/research_ext.ttl | 研究与批量目录的本地类型、属性定义 |
| batch_report.py | 将实际批量结果组织成五步报告 |
| batch_story.py | HTML 第 5、6 章正文与实际截图 |
| quant_runtime.py / quant_agent.py | 复用共享 Agent 框架的量化领域适配与事件流 |
| chat_app.py / chat_ui/ | 独立量化对话服务、流式输出、历史、本体目录与数据核验 |
| chat_tools.py | 因子目录、口径、时间范围、事件检查、真实重算与单证券证据六个工具 |
| research_workflow.py | 原 StockA 单窗口的版本选择、配置修订、权限规则及查询 CLI |
| sql_demo/factor_study.sql | 原单窗口六张表；新批量库的六张表由 batch_research.py 创建 |
| single_story.py / factor_components.py / investment_graph.py | 前四章正文、构件与可点击投资—因子图谱 |
| build_html.py / roadshow_editor.py | 单文件 HTML 生成、分级编号和来源索引 |

更新截图与单文件介绍（从 palantir 目录）：

```bash
node ontology_quant_demo/.work/verify_html.mjs --capture-walkthrough
ontology_quant_demo/.venv/bin/python ontology_quant_demo/build_html.py
```

生成介绍页需要 reference 母版、本地既有资料和已保存的真实问答实录；离线研究不依赖母版或采购业务数据；对话入口依赖同仓库 ontopilot_supplier/ontopilot 共享框架。第 5、6 章的实际截图均以 PNG 内嵌到 HTML。ontology-introduction.md 与参考原稿不修改；共享框架的图工厂和 Schema 入口由两个领域复用。
