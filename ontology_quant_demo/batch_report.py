"""把实际批量计算及按需证据查询结果排成五步报告；不模拟模型回答。"""


def guided_report(batch, study, table, shot):
    counts = batch['counts']
    configs = [dict(实现=c['impl'], 配置=c['config_id'], 复权=c['adjustment'],
                    函数版本=c['function_version'], 窗口='12 个月 / 13 点') for c in batch['configs']]
    scope = table([dict(股票池='ResearchPool（固定模拟池）', 股票数=counts['universe_member'],
                        结果月份='2020-06—2025-05', 月数=60, 输入快照='M1')])
    guided = shot('scope', '01 · 先查本体目录，取得共用的计算口径',
                  'RSTR 的实现与配置供整个股票池共用。目录还登记行情表、分红表、输入快照和允许调用的工具。',
                  scope + table(configs) + '<p class="note">价格与因子值在数据表中；不为每只股票复制一份计算实现，也不把每个数值写成图节点。</p>')
    summary = [dict(实现=r['impl'], 股票数=r['securities'], 月数=r['months'], 因子值条数=r['observations'],
                    动量均值=f"{r['mean_value']:.6%}") for r in batch['summary']]
    differences = [dict(证券=r['security_id'], 观测日期=r['observation_date'],
                        等比动量=f"{r['ratio_value']:.6%}", 等差动量=f"{r['diff_value']:.6%}",
                        差值=f"{r['difference_pp']:.6f} 个百分点") for r in batch['top_differences']]
    comparison = batch['comparison']
    guided += shot('compare', '02 · 程序计算全量，工具只返回汇总与差异样本',
                   f"程序读取 {counts['market_price']:,} 条月度价格，生成 {counts['factor_value']:,} 条因子值，保存在 ClickHouse。",
                   table(summary) + '<h3>两套配置差异最大的 5 个样本</h3>' + table(differences) +
                   f'<p class="note">比较 {comparison["compared_pairs"]:,} 对结果；平均绝对差异 {comparison["mean_absolute_difference_pp"]:.6f} 个百分点。工具汇总响应约 {batch["response_bytes"]:,} 字节，不包含全量行情或因子值。动量均值是描述统计，不是组合收益。</p>')
    evidence = batch['evidence']
    first, last = evidence['prices'][0], evidence['prices'][-1]
    initial = [dict(证券=r['security_id'], 观测日期=r['observation_date'], 实现=r['impl'],
                    配置=r['config_id'], 快照=r['input_snapshot_id'], 动量=f"{r['value']:.6%}") for r in evidence['values']]
    event_rows = [dict(事件=e['event_type'], 生效日期=e['effective_date'], 每股金额=e['amount_per_share']) for e in evidence['events']]
    price_rows = [dict(观测日期=p['observation_date'], 原始价格=p['raw_close'], 输入快照=p['input_snapshot_id']) for p in evidence['prices']]
    guided += shot('signal', '03 · 追问 StockA，才取出窗口和事件依据',
                   f"inspect_stock_window 查询 StockA / 2025-05-31：{first['observation_date']}—{last['observation_date']}，共 13 个模拟月末价格点。",
                   table(initial) + '<h3>窗口内分红：影响复权处理的明确记录</h3>' + table(event_rows) +
                   '<details><summary>展开这次计算使用的 13 点输入</summary>' + table(price_rows) + '</details>' +
                   '<p class="note">两套结果与原 RES-1 / RES-2 对齐；输入属于完整快照 M1。只定位这只股票和这个窗口，不向模型发送整个股票池数据。分红记录不是价格涨跌的因果证明。</p>')
    audits = [dict(角色=r['role'], 结果=r['status'], 说明=r['details']) for r in study['tables']['action_log']]
    configs = [dict(实现=c['impl'], 配置=c['config_id'], 复权=c['adjustment'], 可知时间=c['known_at'])
               for c in study['tables']['config_version'] if c['impl'] == 'RSTR_JY']
    guided += shot('revision', '04 · 修订共用配置，已有研究仍引用原版本',
                   '沿用 StockA 的配置修订演示：viewer 请求被拒绝，researcher 追加 C2。两套初始 C1 的批量研究记录不被改写。',
                   table(audits) + table(configs) + '<p class="note">批量运行 BATCH-001 固定引用两套 C1 和快照 M1。新配置需要新运行；角色检查是本地函数规则。</p>')
    guided += shot('replay', '05 · 研究记录保留引用，按需复查结果',
                   '批量结果在数值表中；研究记录保存股票池、日期范围、实现配置、输入快照和运行时点。',
                   table([dict(运行='BATCH-001', 股票池='ResearchPool', 结果范围='2020-06—2025-05',
                               配置='RSTR_JY C1 / RSTR_TS C1', 输入快照='M1', 运行依据时点=batch['request']['as_of'])]) +
                   '<h3>StockA 的旧时点复现（原末价版本演示）</h3>' + table([
                       dict(记录=r['result_id'], 配置=r['config_id'], 末价版本=r['price_version'], 动量=f"{r['value']:.6%}")
                       for r in study['tables']['factor_result'] if r['result_id'] in ['RES-1', 'RES-4', 'RES-5']]) +
                   '<p class="note">M1 是批量输入快照；V1 / V2 是原单窗口演示的末价版本，含义不同。历史批量计算使用运行时可知的 M1，不冒充逐月信息集回放或策略回测。</p>')
    return guided


def storage_sections(batch, table):
    counts = [dict(数据表='batch_study.' + name, 实际行数=count) for name, count in batch['counts'].items()]
    return '<section id="batch-storage"><h2>批量数据层：实际表与行数</h2>' + table(counts) + \
        '<p>目录在 outputs/batch_catalog.ttl；完整模拟输入在 data/batch/；用于模型的汇总在 outputs/agent_payload.json。单股票证据由查询工具按需获取。</p></section>'
