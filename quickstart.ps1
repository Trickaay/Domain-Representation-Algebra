#!/usr/bin/env pwsh
# Domain Representation Algebra - quickstart (Windows / PowerShell)
# Runs the zero-dependency verification suite. Requires Python 3.10+.
$ErrorActionPreference = 'Stop'
Write-Host 'Domain Representation Algebra - running the verification suite...'
python -B tests/check.py
Write-Host 'Done. To explore the state space visually, open docs/index.html in a browser.'
