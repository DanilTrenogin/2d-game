@echo off
pip install -r requirements.txt >nul 2>&1
pytest --cov=core -v
pause
