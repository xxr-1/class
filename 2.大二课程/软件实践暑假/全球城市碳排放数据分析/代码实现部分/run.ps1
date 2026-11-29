$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3 -m venv .venv
        } elseif (Get-Command python -ErrorAction SilentlyContinue) {
            & python -m venv .venv
        } else { throw 'Install Python 3.11 or newer, then run again.' }
        if ($LASTEXITCODE -ne 0) { throw 'Python environment creation failed.' }
    }
    $pythonExe = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    & $pythonExe -c 'import pandas,numpy,matplotlib,sklearn,plotly,requests'
    if ($LASTEXITCODE -ne 0) {
        & $pythonExe -m pip install -r requirements.txt
        if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Check network and retry.' }
    }
    & $pythonExe -m unittest -v test_analysis
    if ($LASTEXITCODE -ne 0) { throw 'Tests failed.' }
    & $pythonExe analysis.py
    if ($LASTEXITCODE -ne 0) { throw 'Analysis failed.' }
    Start-Process (Join-Path $PSScriptRoot 'outputs/dashboard.html')
} catch {
    Write-Host $_ -ForegroundColor Red
    exit 1
}
