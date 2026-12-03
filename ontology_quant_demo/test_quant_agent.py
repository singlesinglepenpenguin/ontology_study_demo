"""Offline integration checks for shared framework reuse and real quant execution."""
import asyncio
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quant_runtime import build_runtime, agent_tools, FRAMEWORK_ROOT
from quant_agent import stream_agent
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import PrivateAttr
from ontopilot.agent import create_agent_graph
from ontopilot.runtime import OntologyRuntime


class ScriptedModel(BaseChatModel):
    _index: int = PrivateAttr(default=0)
    _responses: list = PrivateAttr(default_factory=list)
    _choices: list = PrivateAttr(default_factory=list)

    @property
    def _llm_type(self):
        return 'offline-integration-test'

    def bind_tools(self, tools, **kwargs):
        assert [tool.name for tool in tools] == ['object_query', 'call_function']
        return self.bind(**kwargs)

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self._choices.append(kwargs.get('tool_choice'))
        if self._index:
            assert any(isinstance(message, ToolMessage) for message in messages)
        response = self._responses[self._index]
        self._index += 1
        return ChatResult(generations=[ChatGeneration(message=response)])


def call(name, params, number):
    return {'name': 'call_function', 'args': {'function_name': name, 'params': params},
            'id': 'call-' + str(number), 'type': 'tool_call'}


class FrameworkIntegration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.runtime = build_runtime(Path(self.temp.name) / 'audit.sqlite')

    def tearDown(self):
        self.temp.cleanup()

    def test_shared_runtime_catalog_and_permissions(self):
        import inspect
        self.assertIs(type(self.runtime), OntologyRuntime)
        self.assertTrue(Path(inspect.getfile(OntologyRuntime)).is_relative_to(FRAMEWORK_ROOT))
        data = self.runtime.query('test', 'researcher', 'Dataset', {'id': 'MonthlyPrices'}, None, None, 'test')
        self.assertEqual(data[0]['id'], 'MonthlyPrices')
        self.assertNotIn('storageTable', data[0])
        with self.assertRaises(PermissionError):
            self.runtime.call_function('test', 'viewer', 'list_factors', {}, 'test')
        tools = agent_tools(self.runtime, 'test')
        self.assertEqual([t.name for t in tools], ['object_query', 'call_function'])
        self.assertNotIn('recommendCarrier', tools[1].description)

    def test_missing_evidence_and_invalid_parameters(self):
        invoke = lambda name, params: self.runtime.call_function('test', 'researcher', name, params, 'test')
        result = invoke('calculate_momentum', dict(factor_id='RSTR', pool_id='ResearchPool',
                        start_date='2020-06-30', end_date='2025-05-31'))
        self.assertEqual(result['status'], 'error')
        self.assertIn('本轮', result['error'])
        self.assertEqual(invoke('get_factor_definition', {'factor_id': 'RSTR', 'sql': 'SELECT 1'})['status'], 'error')
        with self.assertRaises(PermissionError):
            invoke('unregistered_function', {})

    def test_langgraph_tools_real_clickhouse_and_stream(self):
        model = ScriptedModel()
        # A single model response may contain several calls. Execution order
        # matters: the computation must observe the preceding evidence queries.
        model._responses = [AIMessage(content='', tool_calls=[
            call('get_factor_definition', {'factor_id': 'RSTR'}, 1),
            call('get_research_scope', {'pool_id': 'ResearchPool'}, 2),
            call('query_events', {'start_date': '2019-06-30', 'end_date': '2025-05-31'}, 3),
            call('calculate_momentum', {'factor_id': 'RSTR', 'pool_id': 'ResearchPool',
                 'start_date': '2020-06-30', 'end_date': '2025-05-31'}, 4),
        ]), AIMessage(content='已完成实际重算。')]

        async def run():
            return [e async for e in stream_agent([{'role': 'user', 'content': '计算五年动量'}],
                    '测试', asyncio.Lock(), llm=model, runtime=self.runtime)]
        events = asyncio.run(run())
        results = [e for e in events if e['type'] == 'tool_result']
        self.assertEqual([r['tool'] for r in results],
                         ['get_factor_definition', 'get_research_scope', 'query_events', 'calculate_momentum'])
        self.assertTrue(all(r['agent_tool'] == 'call_function' for r in results))
        computed = results[-1]['result']
        self.assertEqual(computed['computed_values'], 28800)
        self.assertEqual(computed['comparison']['compared_pairs'], 14400)
        self.assertTrue(results[-1]['trace_events'])
        self.assertEqual(''.join(e['text'] for e in events if e['type'] == 'answer_delta'), '已完成实际重算。')
        self.assertEqual(len(self.runtime._audit.get_entries()), 4)
        self.assertEqual(model._choices, ['required', None])

    def test_shared_sync_graph_toolnode(self):
        model = ScriptedModel()
        model._responses = [AIMessage(content='', tool_calls=[call('list_factors', {}, 1)]),
                            AIMessage(content='目录查询完成')]
        graph = create_agent_graph(model, agent_tools(self.runtime, 'sync'))
        from langchain_core.messages import HumanMessage
        state = graph.invoke({'messages': [HumanMessage(content='查询目录')], 'user_id': 'test',
                              'role': 'researcher', 'warehouse_id': '', 'turn_id': 'sync',
                              'awaiting_confirmation': False, 'pending_action': None})
        self.assertEqual(state['messages'][-1].content, '目录查询完成')
        self.assertTrue(any(isinstance(m, ToolMessage) for m in state['messages']))


if __name__ == '__main__':
    unittest.main()
