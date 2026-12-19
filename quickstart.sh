#!/usr/bin/env bash
# Domain Representation Algebra - quickstart (macOS / Linux)
# Runs the zero-dependency verification suite. Requires Python 3.10+.
set -euo pipefail
echo 'Domain Representation Algebra - running the verification suite...'
python3 -B tests/check.py
echo 'Done. To explore the state space visually, open docs/index.html in a browser.'
