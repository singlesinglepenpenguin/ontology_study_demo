CREATE DATABASE IF NOT EXISTS onto;
DROP TABLE IF EXISTS onto.event;
CREATE TABLE onto.event (
 event_id String, event_type LowCardinality(String),
 valid_time DateTime('Asia/Shanghai'), announce_time DateTime('Asia/Shanghai'),
 knowledge_time DateTime('Asia/Shanghai'), source LowCardinality(String),
 extractor_ver String, confidence Float32, magnitude Float64, sign Int8, payload String
) ENGINE=MergeTree ORDER BY (event_type,event_id,knowledge_time);
DROP TABLE IF EXISTS onto.link;
CREATE TABLE onto.link (
 src_id String, link_type LowCardinality(String), dst_id String,
 role LowCardinality(String), weight Float64,
 valid_from Date, valid_to Date, disclosed_at DateTime('Asia/Shanghai')
) ENGINE=MergeTree ORDER BY (link_type,src_id,dst_id,valid_from,disclosed_at);
DROP TABLE IF EXISTS onto.action_log;
CREATE TABLE onto.action_log (
 action_id UUID, action_type LowCardinality(String), params String,
 actor String, model_ver String, ts DateTime64(3,'Asia/Shanghai')
) ENGINE=MergeTree ORDER BY ts;
DROP TABLE IF EXISTS onto.statement_version;
CREATE TABLE onto.statement_version (
 statement_id String, version_id String, company_id String, report_period String,
 profit Decimal(18,2), knowledge_time DateTime('Asia/Shanghai'), source String
) ENGINE=MergeTree ORDER BY (company_id,report_period,knowledge_time,version_id);
DROP TABLE IF EXISTS onto.factor_impl;
CREATE TABLE onto.factor_impl (
 impl_id String, descriptor_id String, vendor_id String, adjustment String,
 uses_pit String, function_version String, pipeline_id String
) ENGINE=MergeTree ORDER BY impl_id;
DROP TABLE IF EXISTS onto.factor_value;
CREATE TABLE onto.factor_value (
 impl_id String, security_id String, value Float64, stage String,
 knowledge_time DateTime('Asia/Shanghai')
) ENGINE=MergeTree ORDER BY (impl_id,security_id,stage,knowledge_time);
