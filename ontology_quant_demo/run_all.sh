#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-.venv/bin/python}"
mkdir -p outputs .work
for script in owl_demo/01_layers.py owl_demo/02_reason_hermit.py owl_demo/03_shacl.py owl_demo/04_sparql.py sql_demo/02_asof.py sql_demo/03_propagate.py sql_demo/04_factor_diff.py; do
  name="${script//\//_}"
  "$PY" "$script" | tee "outputs/${name%.py}.txt"
done
"$PY" factor_story_run.py
