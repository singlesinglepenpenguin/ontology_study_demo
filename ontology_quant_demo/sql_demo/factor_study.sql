-- 仅供当前量化路演使用的独立本地库；普通 MergeTree 保留旧版本。
CREATE DATABASE IF NOT EXISTS factor_study;
CREATE TABLE IF NOT EXISTS factor_study.object (
  id String, type String, label String
) ENGINE = MergeTree ORDER BY (type, id);
CREATE TABLE IF NOT EXISTS factor_study.link (
  subject String, predicate String, object String
) ENGINE = MergeTree ORDER BY (subject, predicate, object);
CREATE TABLE IF NOT EXISTS factor_study.price_version (
  security_id String, version String, known_at DateTime('Asia/Shanghai'), last_price Float64
) ENGINE = MergeTree ORDER BY (security_id, known_at, version);
CREATE TABLE IF NOT EXISTS factor_study.config_version (
  impl String, config_id String, vendor String, adjustment String,
  function_version String, known_at DateTime('Asia/Shanghai')
) ENGINE = MergeTree ORDER BY (impl, known_at, config_id);
CREATE TABLE IF NOT EXISTS factor_study.factor_result (
  result_id String, run_id String, researcher String, security_id String,
  impl String, config_id String, price_version String, as_of DateTime('Asia/Shanghai'), value Float64
) ENGINE = MergeTree ORDER BY (impl, as_of, result_id);
CREATE TABLE IF NOT EXISTS factor_study.action_log (
  action_id String, actor String, role String, action String,
  status String, details String, at DateTime('Asia/Shanghai')
) ENGINE = MergeTree ORDER BY (at, action_id);
