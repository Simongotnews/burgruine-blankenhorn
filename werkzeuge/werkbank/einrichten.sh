#!/bin/bash
# Legt die Python-Umgebung neben der Werkbank an (uv, kein Cloud-Dienst)
set -e; cd "$(dirname "$0")"; uv venv -q --allow-existing .venv; uv pip install -q -p .venv/bin/python -r requirements.txt; .venv/bin/python werkbank.py pruefen
