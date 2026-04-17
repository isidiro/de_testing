#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=src
pytest -q
