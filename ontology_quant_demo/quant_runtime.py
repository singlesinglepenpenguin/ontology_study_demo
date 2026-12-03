"""Quant domain adapters for the existing ontopilot_supplier runtime.

The shared framework is imported, not copied. RDF is the object/catalog store;
the registered quant functions continue to use persistent ClickHouse via chDB.
"""
import json
import sys
from pathlib import Path

from rdflib import RDF, RDFS, OWL, URIRef

from batch_research import ROOT, Q
from chat_tools import QuantTools, TOOLS
from presentation import public_data, public_text, internal_run

FRAMEWORK_ROOT = ROOT.parent / 'ontopilot_supplier'
if not (FRAMEWORK_ROOT / 'ontopilot/runtime.py').exists():
    raise RuntimeError('缺少共享框架 ontopilot_supplier/ontopilot；请保留仓库目录结构')
sys.path.insert(0, str(FRAMEWORK_ROOT))

from ontopilot.audit import AuditLogger
from ontopilot.context import ContextBuilder
from ontopilot.functions import FunctionRegistry
from ontopilot.governance import PermissionEvaluator
from ontopilot.runtime import OntologyRuntime
from ontopilot.schema import SchemaRegistry
from ontopilot.tools import create_tools


def local(value):
    return str(value).split('#')[-1]


class RDFObjectStore:
    """Read-only OntoPilot ObjectStore interface over the actual RDF catalog."""

    def __init__(self, graph):
        self.graph = graph

    def records(self, object_type):
        for subject in sorted(set(self.graph.subjects(RDF.type, Q[object_type])), key=str):
            if not isinstance(subject, URIRef):
                continue
            record = {'id': local(subject), 'label': str(self.graph.value(subject, RDFS.label) or local(subject))}
            for predicate in sorted(set(self.graph.predicates(subject)), key=str):
                if not str(predicate).startswith(str(Q)):
                    continue
                values = sorted(local(v) if isinstance(v, URIRef) else str(v) for v in self.graph.objects(subject, predicate))
                record[local(predicate)] = values[0] if len(values) == 1 else values
            yield record

    def query(self, object_type, filters=None, properties=None):
        def matches(record):
            for key, expected in (filters or {}).items():
                actual = record.get(key)
                actual_values = actual if isinstance(actual, list) else [actual]
                allowed = expected if isinstance(expected, list) else [expected]
                if not any(value in allowed for value in actual_values):
                    return False
            return True
        return public_data([{k: v for k, v in r.items() if properties is None or k in properties}
                for r in self.records(object_type) if matches(r)])

    def count(self, object_type, filters=None):
        return len(self.query(object_type, filters))

    def get(self, object_type, object_id):
        return next(iter(self.query(object_type, {'id': object_id})), None)

    def traverse(self, object_type, object_id, link_name, properties=None):
        if not self.get(object_type, object_id):
            return []
        targets = set(self.graph.objects(Q[object_id], Q[link_name]))
        result = []
        for target in sorted(targets, key=str):
            for kind in self.graph.objects(target, RDF.type):
                if str(kind).startswith(str(Q)):
                    record = self.get(local(kind), local(target))
                    if record:
                        result.append({k: v for k, v in record.items() if properties is None or k in properties})
                        break
        return result


def catalog_schema(graph, store):
    classes = {local(c) for c in graph.subjects(RDF.type, OWL.Class) if str(c).startswith(str(Q))}
    classes.update(local(c) for c in graph.objects(None, RDF.type) if str(c).startswith(str(Q)))
    objects = {}
    for name in sorted(classes):
        properties = {'id': {'type': 'string', 'primary_key': True}, 'label': {'type': 'string'}}
        for record in store.records(name):
            properties.update({k: {'type': 'string'} for k in record if k not in properties})
        links = {}
        for subject in graph.subjects(RDF.type, Q[name]):
            for predicate, target in graph.predicate_objects(subject):
                if not str(predicate).startswith(str(Q)) or not isinstance(target, URIRef):
                    continue
                target_type = next((local(c) for c in graph.objects(target, RDF.type) if str(c).startswith(str(Q))), None)
                if target_type:
                    links[local(predicate)] = {'target': target_type, 'foreign_key': local(predicate)}
        objects[name] = {'description': str(graph.value(Q[name], RDFS.label) or name),
                         'properties': properties, 'links': links}
    functions = {}
    for specification in TOOLS:
        f = specification['function']
        required = f['parameters']['required']
        functions[f['name']] = {'description': f['description'], 'returns': 'dict', 'permission': 'researcher',
                               'params': {k: dict(v, required=k in required) for k, v in f['parameters']['properties'].items()}}
    return SchemaRegistry.from_mapping({'object_types': objects, 'functions': functions, 'actions': {}})


class QuantPermissions(PermissionEvaluator):
    def __init__(self, schema):
        self._roles = {'researcher': {'query_types': schema.object_type_names,
                                     'functions': schema.function_names, 'actions': {}}}


class QuantContext(ContextBuilder):
    def __init__(self, service, schema):
        self.service, self.schema = service, schema

    def build(self, user_id, role, warehouse_id):
        definitions = {name: {'description': self.schema.get_object_type(name).description,
                              'properties': self.schema.get_object_type(name).properties,
                              'links': {k: v.target for k, v in self.schema.get_object_type(name).links.items()}}
                       for name in self.schema.object_type_names}
        # Describe the real catalog without marking any function as called.
        return ('当前领域：量化研究；旧 RSTR 数据为模拟，LocalMomentum 使用真实 JY 本地 Parquet。身份来自服务端，角色为 ' + role +
                '\n[本体对象、属性与关系]\n' + json.dumps(definitions, ensure_ascii=False) +
                '\n[目录中的配置与数据引用]\n' + json.dumps(dict(configurations=self.service.configs, datasets=self.service.tables), ensure_ascii=False) +
                '\n[业务工具调用约定]\n通过 call_function(function_name, params) 调用登记的量化业务函数。'
                'object_query 查询 RDF 目录对象；行情和因子值通过业务函数访问 ClickHouse。'
                '上下文不替代本轮查询；旧模拟计算须查询定义、范围和事件。'
                '真实因子构建与回测先 get_factor_lab_contract，再 validate_factor_spec，通过后 run_factor_backtest。'
                '解禁案例先 get_unlock_case_contract，再 query_unlock_calendar；只支持已核对的两份历史公告。'
                '真实研究只读本地Parquet并写本地运行文件，不能修改源数据库。当前没有可执行的业务 Action。')


class QuantFunctions(FunctionRegistry):
    def __init__(self, schema, store, service):
        self._schema, self._store = schema, store
        specs = {t['function']['name']: t['function'] for t in TOOLS}

        def handler(name):
            def execute(params):
                try:
                    spec = specs[name]['parameters']
                    if not isinstance(params, dict) or set(params) - set(spec['properties']):
                        raise ValueError('业务函数参数不符合已登记接口')
                    if any(k not in params for k in spec['required']):
                        raise ValueError('缺少必填参数：' + ', '.join(spec['required']))
                    if any(not isinstance(v, str) for v in params.values()):
                        raise TypeError('本例业务参数必须为字符串')
                    if name == 'inspect_factor_run':
                        params = {**params, 'run_id': internal_run(params['report_ref'])}
                        params.pop('report_ref')
                    return public_data(service.call(name, params))
                except (ValueError, TypeError, KeyError, AssertionError) as exc:
                    return {'status': 'error', 'error': public_text(str(exc))}
            return execute

        self._fns = {name: handler(name) for name in schema.function_names}


def build_runtime(audit_path=None):
    service = QuantTools()
    store = RDFObjectStore(service.graph)
    schema = catalog_schema(service.graph, store)
    permissions = QuantPermissions(schema)
    path = Path(audit_path or ROOT / '.work/quant-agent-audit.sqlite')
    path.parent.mkdir(parents=True, exist_ok=True)
    return OntologyRuntime(schema, store, permissions, QuantContext(service, schema),
                           QuantFunctions(schema, store, service), None, AuditLogger(str(path)))


def agent_tools(runtime, turn_id, user_id='local-researcher'):
    # Use the supplier framework's actual @tool wrappers and runtime dispatch.
    tools = [t for t in create_tools(runtime, user_id, 'researcher', turn_id)
             if t.name in ('object_query', 'call_function')]
    descriptions = {name: {'description': runtime._schema.get_function(name).description,
                           'params': runtime._schema.get_function(name).params}
                    for name in runtime._schema.function_names}
    next(t for t in tools if t.name == 'call_function').description = (
        '调用当前量化本体登记的业务函数。function_name 必须是下列名称，params 按对应定义填写：\n' +
        json.dumps(descriptions, ensure_ascii=False))
    return tools
