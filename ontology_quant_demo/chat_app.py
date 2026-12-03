"""基于共享 OntoPilot / LangGraph 的量化对话、POST-SSE 与数据核验。"""
import argparse
import asyncio
import json
import logging
import os
import sqlite3
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from batch_research import ROOT, DB_PATH, query, quote
from chat_tools import QuantTools, TOOLS, LABELS
from presentation import public_data, public_text, internal_run, RUNS

STORE = ROOT / '.work/quant-chat.sqlite'
TOOL_LOCK = asyncio.Lock()
BUSY = set()
PROMPT = '''你是量化研究助手，使用本体登记的定义、配置、数据引用和业务工具辅助研究。全程中文，简洁解释，结论必须来自本轮实际工具结果。
用户问因子有哪些：调用 list_factors；问计算方式：调用 get_factor_definition。指标与实现必须区分。
用户要求“按统一 RSTR 口径，计算指定股票池最近五年的月度动量，比较不同复权配置的结果”：
1. 主动调用 get_factor_definition 查询 RSTR；2. get_research_scope 查询 ResearchPool（唯一登记的股票池）；
3. 根据 scope 的 input_start/input_end/as_of 调用 query_events，查询全研究池，不传单只股票；
4. 根据 scope 的 result_start/result_end 调用 calculate_momentum，比较两套已登记配置。
请在本轮执行这些查询，聊天历史不能代替本轮查询。先查口径和范围，再查时间事件，再算，不跳过任何一步。
最近五年按示例数据最新完整月份为锚，明确返回的实际日期；不要假称拥有今天的行情，也不要无端反问用户已由工具明确的信息。
事件中现金分红影响复权处理，不自动修改窗口或切换配置，不推断它导致市场涨跌。数据未覆盖的事件不能说不存在。
单股票追问调用 inspect_stock_window；需要进一步时间筛选时调用 query_events。不能编造工具成功、因子值、SQL 或计算结果。
批量数值由程序处理，只解释工具返回的汇总和差异样本；不请求全量行情逐行阅读。动量均值不是组合收益，不宣称策略有效。
数据是模拟的，方法是 simple_momentum_v1，不是完整 CNE6 RSTR。只提供研究查询和计算，不具备交易下单、修改配置或审批能力。
工具返回 status=error 时说明或按错误修正参数，不能说计算成功。无需复述完整 JSON；界面仅展示教学所需依据。
最终说明采用的两套配置、数据时段、事件处理和关键比较结果。'''
PROMPT += '''\n数值统一用百分比表达，差异用百分点。均值是全部证券×月份观测的统计，不能称为某一月的横截面均值。
C1 在每个实现内独立编号，不能称作一个全局配置。只解释本轮证据支持的内容；没有检验就不推断“分红累积使差异放大”等规律。
价格是模拟序列，不能断言“分红导致某次价格跳变”；应说明窗口中记录的分红按配置参与复权，不作市场因果判断。'''
PROMPT += '''\n[真实数据因子构建与回测，优先遵守此段]
当前新增 LocalMomentum 真实研究模块；“数据模拟、只有RSTR、没有策略回测”只适用于旧RSTR工具。
用户要求真实数据、构建因子、设计动量/反转、组合回测时，调用 get_factor_lab_contract 读取真实 JY 快照及默认配方。
根据请求组装 spec_json（JSON字符串）；未明确参数使用工具给出的默认值，不擅自搜索最优参数。
接着 validate_factor_spec 校验该配方；只有返回 status=valid 才能对同一配方调用 run_factor_backtest。
用户未限定日期时使用默认配方日期，说明真实数据覆盖和实际回测日期。新模块完全在本地Parquet上计算，不修改源数据库。
失败必须报告约束与失败原因；不得以旧模拟数据代替。结果用实际分组收益、同池基准、RankIC、回撤、成本解释。
最终说明固定12只样本、当前版本后复权快照而非历史版本PIT、成交和费用假设；不把教学验证说成投资有效。
工具返回教学报告入口；按 report_ref 可用 inspect_factor_run 追查单证券信号及成交。
分组必须遵守 group_order 和 display_summary：Q1为低分组、Qn为高分组，禁止自行改成Q1最高。
优先直接使用工具的display_summary展示收益。Rank IC、ICIR和夏普是无量纲数字，不按收益率格式写百分号。
最终讲解材料是《投研本体入门.html》。本案例仅为第8站之后的动量扩展，能力边界以工具的teaching_alignment为准。
不能声称已实现MCP、历史实体解析、仅改本体自动新增工具、审批写回或材料中的Haiku财报实测。
start/end不是as_of；下载时间不是历史可知时间。要求还原历史可见版本、历史成分或关系时，明确说明本例缺少这些输入，不能用当前快照冒充。
面向初次接触因子的用户：默认先用一句话回答研究问题，再用两小段说明“怎么算”和“结果能说明什么”。除非用户要求详解，控制在约250个中文字内。
回测成功时，默认最终回答直接使用工具的reader_summary三段文本。这是程序根据未舍入收益生成的说明，不要自行重新计算或改写其中数字。仅在用户明确要求更多分析时再补充。
界面已展示高分组、基准、收益差、完整分组表及可点击报告入口；不要再重复这些表格、配方JSON、Rank IC/ICIR、运行编号、费率缩写或文件路径。上文要求的数值与口径已由结果卡和报告展示，不需要在默认回答中再次罗列。
用“过去涨幅较高的一组”“同一批股票的等权组合”解释动量高分组和基准；反转高分组是过去表现较弱的一组。必须提技术术语时，紧跟一句白话解释。
不要主动罗列MCP、PIT、SHACL等缩写；保留事实边界，用“固定12只股票、当前版本价格未核验当时可见性、成交和费用采用教学假设”表达。仍需明确结果不能证明策略有效。
工具失败时，先说未完成，再说哪项参数不符合什么规则和如何调整。没有成功结果时不能给出回测结论。
这是《投研本体入门》的配套小实验：先明确动量含义和数据口径，再由程序检查规则，最后计算并核对证据。本体不自己执行，模型只选工具和填参数。不能把收益好坏当成本体价值。
不得输出内部运行编号、快照标识、指纹、文件路径、数据库连接或原始审计记录。追溯用证券代码、输入日期与价格、公式和成交日期说明，不使用内部标识。
'''

PROMPT += '''\n[第6站：真实解禁公告案例]
用户问解禁、股东上市流通安排或解禁是否等于卖出时，先 get_unlock_case_contract，再 query_unlock_calendar。
未指定观察日期的教学请求用规范给出的默认日期，并明确这是历史两家公司样本；用户明确要求今天或全市场时，不得偷换为历史样本。
必须通过工具重算，不凭记忆填数字；计算结果带股东、股数、分母和原始公告链接。可引导打开 /cases/unlock。
解禁不等于减持计划或实际卖出。本例没有减持计划/成交数据，未知不能填零，不能估算卖出量或作涨跌判断。
只按本例收录公告的披露日筛选；未显示不表示当时市场上不存在其他相关公告。
凌云光的不减持承诺是公告中的事实，不代表本例核验了未来履行；天岳先进的其他条件未逐项判定。
这些工具新增了局部的公告时间筛选，不等于完整历史关系或数据版本系统。不要声称查询了当前全市场。
'''


def load_env():
    path = ROOT / '.env'
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip() and not line.lstrip().startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"\''))
    for name in ['all_proxy', 'ALL_PROXY', 'http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY']:
        value = os.environ.get(name, '')
        if value and '://' not in value:
            os.environ[name] = 'http://' + value


def connection():
    conn = sqlite3.connect(STORE)
    conn.row_factory = sqlite3.Row
    return conn


def initialise():
    STORE.parent.mkdir(exist_ok=True)
    with connection() as db:
        db.execute('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, owner TEXT, title TEXT, updated REAL)')
        db.execute('CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, session_id TEXT, role TEXT, content TEXT, tools TEXT)')


def require_session(owner, sid):
    with connection() as db:
        record = db.execute('SELECT * FROM sessions WHERE id=? AND owner=?', (sid, owner)).fetchone()
    if record is None:
        raise HTTPException(404, '对话不存在')
    return dict(record)


def history(sid):
    with connection() as db:
        records = db.execute('SELECT role,content,tools FROM messages WHERE session_id=? ORDER BY id', (sid,)).fetchall()
    return [dict(role=r['role'], content=r['content'], tools=json.loads(r['tools'] or '[]')) for r in records]


def save_turn(sid, message, answer, tools):
    with connection() as db:
        db.execute('INSERT INTO messages(session_id,role,content,tools) VALUES (?,?,?,?)', (sid, 'user', message, '[]'))
        db.execute('INSERT INTO messages(session_id,role,content,tools) VALUES (?,?,?,?)', (sid, 'assistant', answer, json.dumps(tools, ensure_ascii=False)))
        db.execute('UPDATE sessions SET updated=? WHERE id=?', (time.time(), sid))


async def agent_turn(messages, user_id='local-researcher'):
    from quant_agent import stream_agent
    answer_parts = []
    async for event in stream_agent(messages, PROMPT, TOOL_LOCK, user_id=user_id):
        if event['type'] == 'answer_delta':
            answer_parts.append(event['text'])
        else:
            yield public_data(event)
    if answer_parts:
        yield dict(type='answer_delta', text=public_text(''.join(answer_parts)))


class ChatBody(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = None


@asynccontextmanager
async def lifespan(app):
    load_env()
    initialise()
    from factor_lab.prepare_data import DEFAULT_DATA
    if not DB_PATH.exists() and not (DEFAULT_DATA / 'manifest.json').exists():
        raise RuntimeError('请先运行 python -m factor_lab.prepare_data 下载真实行情；旧模拟示例可另用 run_factor_demo.sh')
    yield


app = FastAPI(title='OntoPilot · 量化本体研究 Demo', lifespan=lifespan)


@app.middleware('http')
async def browser_identity(request, call_next):
    # 本机单人 Demo：以浏览器 cookie 隔离对话，不采用模型传来的用户或角色。
    owner = request.cookies.get('quant_demo_owner')
    if not owner or len(owner) != 32 or any(c not in '0123456789abcdef' for c in owner):
        owner = uuid.uuid4().hex
    request.state.owner = owner
    if request.method in ['POST', 'PATCH', 'DELETE']:
        from urllib.parse import urlparse
        origin = request.headers.get('origin')
        if origin and urlparse(origin).netloc != request.headers.get('host'):
            from fastapi.responses import JSONResponse
            return JSONResponse({'detail': '仅允许本机页面发起请求'}, status_code=403)
    response = await call_next(request)
    if request.cookies.get('quant_demo_owner') != owner:
        response.set_cookie('quant_demo_owner', owner, httponly=True, samesite='strict', max_age=365 * 86400)
    return response


@app.get('/api/health')
def health():
    return dict(status='ok', ontology='quant-rstr', model=os.environ.get('DEEPSEEK_MODEL', 'deepseek-flash'),
                model_configured=bool(os.environ.get('DEEPSEEK_API_KEY')), agent_framework='OntoPilot / LangGraph')


@app.get('/api/sessions')
def sessions(request: Request):
    with connection() as db:
        return dict(sessions=[dict(id=r['id'], title=public_text(r['title']), updated=r['updated']) for r in db.execute('SELECT id,title,updated FROM sessions WHERE owner=? ORDER BY updated DESC', (request.state.owner,))])


@app.get('/api/sessions/{sid}')
def session(sid: str, request: Request):
    record = require_session(request.state.owner, sid)
    record.pop('owner')
    record['title'] = public_text(record['title'])
    return dict(**record, messages=public_data(history(sid)))


@app.patch('/api/sessions/{sid}')
async def rename(sid: str, request: Request):
    require_session(request.state.owner, sid)
    body = await request.json()
    title = str(body.get('title', '')).strip()[:80]
    if not title:
        raise HTTPException(400, '标题不能为空')
    with connection() as db:
        db.execute('UPDATE sessions SET title=? WHERE id=?', (title, sid))
    return dict(status='ok')


@app.delete('/api/sessions/{sid}')
def delete(sid: str, request: Request):
    require_session(request.state.owner, sid)
    if sid in BUSY:
        raise HTTPException(409, '对话正在处理中')
    with connection() as db:
        db.execute('DELETE FROM messages WHERE session_id=?', (sid,))
        db.execute('DELETE FROM sessions WHERE id=?', (sid,))
    return dict(status='ok')


@app.get('/api/ontology')
def ontology():
    rt = QuantTools()
    return public_data(dict(factors=rt.list_factors(), definition=rt.get_factor_definition('RSTR'),
                tools=[dict(name=t['function']['name'], description=t['function']['description']) for t in TOOLS],
                dataset_snapshot=snapshot_metadata(), factor_lab=rt.factor_lab.get_factor_lab_contract()))


def snapshot_metadata():
    return json.loads((ROOT / 'data/batch/manifest.json').read_text())


@app.get('/api/data/{table}')
async def inspect(table: str, security_id: str = '', limit: int = 20, offset: int = 0):
    from factor_lab.prepare_data import DEFAULT_DATA
    real_tables = {'jy_prices': 'ashare_stock_price.parquet',
                   'jy_adjusted': 'ashare_stock_price_backward.parquet',
                   'jy_suspend': 'ashare_stock_suspend.parquet'}
    if table in real_tables:
        import pandas as pd
        limit, offset = max(1, min(limit, 50)), max(0, offset)
        path = DEFAULT_DATA / real_tables[table]
        if not path.exists():
            raise HTTPException(404, '请先下载真实 JY 快照')
        frame = pd.read_parquet(path)
        if security_id:
            frame = frame[frame.stock_code == security_id]
        frame = frame.sort_values(['date', 'stock_code'])
        rows = json.loads(frame.iloc[offset:offset + limit].to_json(orient='records', date_format='iso'))
        return dict(table=table, source='JY', synthetic_data=False, total=len(frame),
                    rows=rows, offset=offset, limit=limit)
    names = ['universe_member', 'market_price', 'corporate_event', 'implementation_config', 'factor_value', 'research_run']
    if table not in names:
        raise HTTPException(404, '未知数据表')
    limit, offset = max(1, min(limit, 50)), max(0, offset)
    where = ' WHERE security_id=' + quote(security_id) if security_id and table in ['universe_member', 'market_price', 'corporate_event', 'factor_value'] else ''
    def read():
        from chdb.session import Session
        db = Session(str(DB_PATH))
        try:
            total = query(db, 'SELECT count() AS n FROM batch_study.' + table + where)[0]['n']
            order = dict(universe_member='security_id', market_price='security_id,observation_date',
                         corporate_event='security_id,effective_date', implementation_config='impl',
                         factor_value='security_id,observation_date,impl', research_run='run_id')[table]
            records = query(db, 'SELECT * FROM batch_study.' + table + where + ' ORDER BY ' + order +
                            f' LIMIT {limit} OFFSET {offset}')
            return dict(table=table, total=total, rows=records, offset=offset, limit=limit)
        finally:
            db.close()
    async with TOOL_LOCK:
        return public_data(await asyncio.to_thread(read))


@app.post('/api/chat/live')
async def chat(body: ChatBody, request: Request):
    message = body.message.strip()
    if not message:
        raise HTTPException(400, '请输入问题')
    sid = body.session_id
    if sid:
        require_session(request.state.owner, sid)
    else:
        sid = uuid.uuid4().hex
        with connection() as db:
            db.execute('INSERT INTO sessions VALUES (?,?,?,?)', (sid, request.state.owner, message[:32], time.time()))
    if sid in BUSY:
        raise HTTPException(409, '请等待本轮回答完成')
    BUSY.add(sid)
    messages = [dict(role=m['role'], content=m['content']) for m in history(sid)[-12:]]
    messages.append(dict(role='user', content=message))
    async def stream():
        answer, traces = '', []
        def encode(event):
            return 'data: ' + json.dumps(event, ensure_ascii=False) + '\n\n'
        yield encode(dict(type='session', session_id=sid))
        try:
            async for event in agent_turn(messages, request.state.owner):
                if event['type'] == 'answer_delta':
                    answer += event['text']
                if event['type'] == 'tool_result':
                    traces.append(event)
                yield encode(event)
            save_turn(sid, message, answer, traces)
            yield encode(dict(type='complete', session_id=sid, tool_count=len(traces)))
        except asyncio.CancelledError:
            raise
        except (RuntimeError, httpx.HTTPError, ValueError) as exc:
            text = str(exc) if isinstance(exc, RuntimeError) else '网络或模型响应异常，请检查本机代理后重试'
            yield encode(dict(type='error', message=public_text(text)))
        except Exception:
            logging.getLogger(__name__).exception('Quant Agent turn failed')
            yield encode(dict(type='error', message='处理失败，本轮未保存；请检查本机服务日志并重试'))
        finally:
            BUSY.discard(sid)
    return StreamingResponse(stream(), media_type='text/event-stream', headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


@app.get('/')
def index():
    return FileResponse(ROOT / 'chat_ui/index.html')


@app.get('/cases/unlock')
def unlock_page():
    return FileResponse(ROOT / 'unlock_case/index.html')


@app.get('/api/cases/unlock')
def unlock_query(as_of: str = '2025-07-04', metric: str = 'unlock_ratio', stock_code: str = ''):
    from unlock_case.runtime import call
    try:
        return call('query_unlock_calendar', dict(as_of=as_of, metric=metric, stock_code=stock_code))
    except ValueError as exc:
        raise HTTPException(422, public_text(str(exc))) from exc


@app.get('/cases/unlock/documents/{stock_code}')
def unlock_document(stock_code: str):
    if stock_code not in {'688400', '688234'}:
        raise HTTPException(404, '没有收录这份公告')
    return FileResponse(ROOT / '.work/unlock-case' / (stock_code+'.pdf'), media_type='application/pdf')


app.mount('/static', StaticFiles(directory=ROOT / 'chat_ui'), name='static')
@app.get('/reports/{reference}/{artifact}')
def teaching_report(reference: str, artifact: str):
    if artifact not in {'report.html', 'research.png', 'backtest.xlsx', 'signals.csv', 'daily.csv', 'trades.csv', 'holdings.csv', 'ic.csv'}:
        raise HTTPException(404, '没有这项教学资料')
    try:
        directory = RUNS / internal_run(reference)
    except ValueError as exc:
        raise HTTPException(404, str(exc)) from exc
    from factor_lab.report import write_report
    import pandas as pd
    export = ROOT / '.work/teaching-exports' / reference
    template = ROOT / 'factor_lab/report.py'
    if not (export / 'report.html').exists() or (export / 'report.html').stat().st_mtime < template.stat().st_mtime:
        export.mkdir(parents=True, exist_ok=True)
        result = json.loads((directory / 'summary.json').read_text())
        frames = {name: pd.read_parquet(directory / (name + '.parquet'))
                  for name in ['daily', 'ic', 'signals', 'trades', 'holdings']}
        write_report(result, frames['daily'], frames['ic'], frames['signals'], export)
        for name, frame in frames.items():
            frame.to_csv(export / (name + '.csv'), index=False)
    return FileResponse(export / artifact)


@app.get('/api/lesson/evidence/{reference}')
def lesson_evidence(reference: str):
    import pandas as pd
    from factor_lab.tools import FactorLabTools
    try:
        run_id = internal_run(reference)
        signals = pd.read_parquet(RUNS / run_id / 'signals.parquet')
        row = signals.sort_values(['signal_date', 'stock_code']).iloc[0]
        evidence = FactorLabTools().inspect_factor_run(run_id, row.stock_code, str(row.signal_date.date()))
    except ValueError as exc:
        raise HTTPException(404, public_text(str(exc))) from exc
    return public_data(evidence)



if __name__ == '__main__':
    import uvicorn
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8010)
    args = parser.parse_args()
    uvicorn.run(app, host='127.0.0.1', port=args.port)
