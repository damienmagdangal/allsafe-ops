#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
docker build -t allsafe-ops-lab:1 lab
.venv/bin/python -m allsafe_ops init
