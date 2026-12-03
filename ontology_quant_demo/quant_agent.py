"""Streaming adapter for the shared OntoPilot LangGraph agent."""
import asyncio
import json
import os
import time
import uuid

from quant_runtime import build_runtime, agent_tools
from chat_tools import LABELS
from presentation import public_text
from ontopilot.agent import create_agent_graph
from ontopilot.llm import create_llm_from_config
from ontopilot.prompt import PromptBuilder
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage


async def stream_agent(messages, domain_prompt, tool_lock, *, llm=None, runtime=None, user_id='local-researcher'):
    runtime = runtime or build_runtime()
    turn_id = str(uuid.uuid4())
    tools = agent_tools(runtime, turn_id, user_id)
    if llm is None:
        key = os.environ.get('DEEPSEEK_API_KEY')
        if not key:
            raise RuntimeError('请在本机 .env 中配置 DEEPSEEK_API_KEY 后重启服务')
        llm = create_llm_from_config(dict(
            provider='openai_compatible', model=os.environ.get('DEEPSEEK_MODEL', 'deepseek-flash'),
            api_key=key, base_url=os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com').rstrip('/'),
            temperature=0, max_tokens=3000))
        llm = llm.model_copy(update={'streaming': True, 'extra_body': {'thinking': {'type': 'disabled'}},
                                     'request_timeout': 100, 'max_retries': 0})
    context = runtime.build_context(user_id, 'researcher', '', turn_id)
    prompt = PromptBuilder(runtime._schema, runtime._governance).build_system_prompt(
        'researcher', '', context, runtime._schema.function_names, [])
    prompt = public_text(prompt)
    prompt += ('\n[量化领域约定]\n' + domain_prompt +
               '\n以上提到的 list_factors 等名称均为登记的业务函数，'
               '通过 call_function(function_name="对应名称", params={...}) 调用。'
               '本轮必须先调用业务函数取得依据，再回答；工具结果优先于历史对话。'
               '当前仅有 object_query 和 call_function 两个工具，不提供操作或仿真工具。')
    conversation = [SystemMessage(content=prompt)]
    for m in messages:
        cls = HumanMessage if m['role'] == 'user' else AIMessage
        conversation.append(cls(content=public_text(m['content'])))
    graph = create_agent_graph(llm, tools, serialize_tools=True, require_first_tool=True)
    state = dict(messages=conversation, user_id=user_id, role='researcher', warehouse_id='',
                 turn_id=turn_id, awaiting_confirmation=False, pending_action=None)
    started, pending, public_chars = {}, {}, 0
    # chDB sessions for the same path cannot overlap. This turn owns the shared
    # database lock; ToolNode runs declared calls sequentially within the turn.
    async with tool_lock:
        async for event in graph.astream_events(state, version='v2', config={'recursion_limit': 24}):
            kind, name, data = event['event'], event.get('name'), event.get('data', {})
            if kind == 'on_chat_model_stream':
                chunk = data['chunk']
                if isinstance(chunk.content, str) and chunk.content:
                    public_chars += len(chunk.content)
                    yield dict(type='answer_delta', text=chunk.content)
            elif kind == 'on_chat_model_end':
                output = data.get('output')
                if output and output.response_metadata.get('finish_reason') in ('length', 'content_filter'):
                    raise RuntimeError('模型回答未完整结束，请缩短问题后重试')
                # Non-streaming models are also useful for offline verification.
                if output and not public_chars and isinstance(output.content, str) and output.content:
                    yield dict(type='answer_delta', text=output.content)
                public_chars = 0
            elif kind == 'on_tool_start' and name in ('call_function', 'object_query'):
                args = data.get('input', {})
                function = args.get('function_name', name)
                payload = dict(call_id=event['run_id'], tool=function, agent_tool=name,
                               label=LABELS.get(function, '查询本体对象'),
                               arguments=args.get('params', args), turn_id=turn_id)
                started[event['run_id']] = time.monotonic()
                pending[event['run_id']] = payload
                yield dict(type='tool_start', **payload)
            elif kind == 'on_tool_end' and event['run_id'] in pending:
                payload = pending.pop(event['run_id'])
                result = data.get('output')
                if isinstance(result, ToolMessage):
                    result = result.content
                if isinstance(result, str):
                    try:
                        result = json.loads(result)
                    except json.JSONDecodeError:
                        result = {'status': 'error', 'error': result}
                yield dict(type='tool_result', **payload, result=result,
                           duration_ms=round((time.monotonic() - started.pop(event['run_id'])) * 1000),
                           trace_events=[t.to_dict() for t in runtime.get_trace_events(turn_id)])
