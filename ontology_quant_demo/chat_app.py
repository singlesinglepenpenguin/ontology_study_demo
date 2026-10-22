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
工具返回 status=error 时说明或按错误修正参数，不能说计算成功。无需复述完整 JSON；表格和工具原始结果已由界面展示。
最终说明采用的两套配置、数据时段、事件处理和关键比较结果。'''
PROMPT += '''\n数值统一用百分比表达，差异用百分点。均值是全部证券×月份观测的统计，不能称为某一月的横截面均值。
C1 在每个实现内独立编号，不能称作一个全局配置。只解释本轮证据支持的内容；没有检验就不推断“分红累积使差异放大”等规律。
价格是模拟序列，不能断言“分红导致某次价格跳变”；应说明窗口中记录的分红按配置参与复权，不作市场因果判断。'''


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
    async for event in stream_agent(messages, PROMPT, TOOL_LOCK, user_id=user_id):
        yield event


class ChatBody(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = None


@asynccontextmanager
async def lifespan(app):
    load_env()
    initialise()
    if not (ROOT / 'outputs/batch_catalog.ttl').exists() or not DB_PATH.exists():
        raise RuntimeError('请先运行 bash run_factor_demo.sh 生成量化目录和数据')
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
        return dict(sessions=[dict(r) for r in db.execute('SELECT id,title,updated FROM sessions WHERE owner=? ORDER BY updated DESC', (request.state.owner,))])


@app.get('/api/sessions/{sid}')
def session(sid: str, request: Request):
    record = require_session(request.state.owner, sid)
    record.pop('owner')
    return dict(**record, messages=history(sid))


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
    return dict(factors=rt.list_factors(), definition=rt.get_factor_definition('RSTR'),
                tools=[dict(name=t['function']['name'], description=t['function']['description']) for t in TOOLS],
                dataset_snapshot=snapshot_metadata())


def snapshot_metadata():
    return json.loads((ROOT / 'data/batch/manifest.json').read_text())


@app.get('/api/data/{table}')
async def inspect(table: str, security_id: str = '', limit: int = 20, offset: int = 0):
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
        return await asyncio.to_thread(read)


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
            yield encode(dict(type='error', message=text))
        except Exception:
            logging.getLogger(__name__).exception('Quant Agent turn failed')
            yield encode(dict(type='error', message='处理失败，本轮未保存；请检查本机服务日志并重试'))
        finally:
            BUSY.discard(sid)
    return StreamingResponse(stream(), media_type='text/event-stream', headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


@app.get('/')
def index():
    return FileResponse(ROOT / 'chat_ui/index.html')


app.mount('/static', StaticFiles(directory=ROOT / 'chat_ui'), name='static')


if __name__ == '__main__':
    import uvicorn
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8010)
    args = parser.parse_args()
    uvicorn.run(app, host='127.0.0.1', port=args.port)
