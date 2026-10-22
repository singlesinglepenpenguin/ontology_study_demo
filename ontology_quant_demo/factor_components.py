"""一张贯穿投资对象、因子配置与研究结果的图谱。"""
from roadshow_editor import table
from investment_graph import overview


def introduction_section(data):
    c = '''<h3>四类构成要素与知识分层</h3>
<p>用四类要素理解本文的本体。量化研究员关心的因子并不悬在股票世界之外：<b>研究员研究证券、维护计算实现；实现定义怎样计算指标；每个因子结果同时关联证券、实现和输入版本。</b></p>'''
    c += table(['要素','含义','同一量化例子','本地实现中的对应'],[
        ('类 Class','概念分类，可用 is-a 组成子类层次','Security、Company、Researcher、FactorImplementation；PriceDescriptor 是 FactorDefinition 的一种','OWL 类定义；数据库按对象类型存放记录'),
        ('个体 Individual','类的具体成员，以 type 关系归类','证券 StockA、研究员 X研究员、指标 RSTR、计算实现 RSTR_JY、结果 RES-1','带唯一 ID 的 RDF 对象及表中记录'),
        ('属性 Property','对象属性连接两个个体；数据属性连接个体与值','X研究员 covers StockA；RES-1 calculatedBy RSTR_JY；RES-1 的 value 为计算值','RDF 关系 / ClickHouse link 表；普通字段'),
        ('公理 Axiom','规定逻辑含义，如定义域、值域、互斥与基数','实现价格指标的计算实现归为 PriceImpl；一种实现至多一个复权方式；指标定义与计算实现互斥','OWL / HermiT 处理逻辑；SHACL 检查显式字段；Python 检查操作条件'),
    ])
    c += '''<p>类、属性的定义及相关公理构成<b>术语层 T-Box</b>，说明有哪些类型和规则；具体个体及其事实构成<b>断言层 A-Box</b>。可以类比为 schema 与数据，但数据库约束不等同于 OWL 推理。以下图中节点表示类型，例如“证券 Security”；点击后看到的“StockA”是个体；关系名的定义在规则层，StockA issuedBy ExampleCo 是一条具体事实。</p>'''
    c += '<p data-track-only="equity">可以把计算实现理解为一份有编号的计算配方，因子结果则是对某只股票、某个研究时点按配方算出的数值。配方和结果分别建模，才知道数值从哪里来。</p>'
    c += overview(data)
    c += '<p><b>计算实现为什么是类？</b>同一个指标可以有多套独立配置，需要分别记录数据商、复权、公式版本及关联结果。因此 FactorImplementation 是类，RSTR_JY / RSTR_TS 是个体；真正执行计算的是程序函数。只需要存一段公式文字时，也可以把公式做成属性。</p>'

    c += '<p class="model-note">图中的现金分红就是后续复权计算使用的那次事件；行情版本、两套实现和股票级结果也会在后文逐项展开。</p>'
    return c


def component_section():
    c = '''<span id="blocks"></span><h3>构件逐个讲</h3>
<p>沿用前面的投资—因子图谱，看看 Palantir 的构件思想如何对应研究工作。本例以开放工具实现部分能力；OWL 类与 Palantir Object Type 是不同技术机制。</p>'''
    c += table(['构件','含义','放到同一研究过程中'],[
        ('Object Type / Object<br>类型 / 对象','规定一类对象的结构，并给具体对象身份','Researcher / X研究员、Security / StockA、FactorImplementation / RSTR_JY、FactorObservation / RES-1；本地已建模'),
        ('Property<br>属性','对象的字段或取值','配置的函数版本、结果的 value / configId、行情的可知时间；已保存'),
        ('Shared Property<br>共享属性','多个对象类型复用同一份属性定义','行情与配置统一“可知时间”的含义；本地约定已统一，未配置 Palantir 平台共享属性'),
        ('Interface<br>接口','为多种对象约定共同字段与能力','行情版本和配置版本可实现统一“版本化记录”接口；属于扩展设计，当前以普通表实现，不是数据商供数 API'),
        ('Link Type<br>关系类型','定义对象怎样关联','X研究员 covers StockA、X研究员 maintains RSTR_JY、RSTR_JY implements RSTR、RES-1 forSecurity StockA；RDF 和 link 表均可查'),
        ('Object Set<br>对象集合','按条件与关联取得一组对象','找到 X研究员 维护、实现 RSTR 的两套配置，再计算其覆盖的 StockA；已用 SPARQL 查询'),
        ('Function<br>函数','执行查询、校验或计算','读配置与价格的时点版本，复权并计算简单动量；已执行并保存结果'),
        ('Action Type<br>操作类型','封装受控变更，检查参数、条件与权限','将 RSTR_JY 从 C1 等比修订为 C2 等差；已演示拒绝 viewer、校验候选配置、检查依据版本、追加新版本'),
        ('Writeback<br>编辑与回写','保存确认后的编辑，供后续查询使用','配置 C2 写入独立版本表，重算读到 C2，旧配置 C1 和原始价格保留；本地已实现，非 Palantir 平台回写服务'),
        ('自动触发','满足条件后通知或调用函数','价格 V2 到达后自动提醒相关研究员；当前由脚本显式重算，没有自动调度服务'),
        ('LLM 逻辑 / Agent','理解请求，调用对象查询、函数与授权操作','可回答“我研究的股票，两套动量为什么不同”；将研究问题映射成对象查询和函数调用；修改配置仍走受控操作'),
        ('权限与标记','控制对象读取及操作权限','当前仅演示函数中的 viewer / researcher 角色规则；未实现登录认证、数据行权限或平台安全标记'),
        ('对象客户端 / SDK','供应用调用对象查询与操作','本地使用 RDF / SQL / Python；未接入 Palantir OSDK'),
    ])
    c += '''<div class="callout"><b class="h">研究员得到什么</b><p>从一条因子结果，就能找到它属于哪只股票、采用哪套实现、读到哪个行情和配置版本。研究员换人或把查询交给 Agent 时，使用的仍是相同对象与关系；修订计算规范后，还能回到过去时点复现旧结果。</p></div>
<h4>同一研究请求怎样完成</h4><div class="fig"><div class="flow"><span>X研究员 → 覆盖 StockA</span><span>找到两套 RSTR 实现</span><span>按时点选择配置与价格</span><span>执行复权和计算</span><span>保存股票级结果</span><span>修订后重算并保留历史</span></div></div>'''
    return c
