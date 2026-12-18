@echo off
cd /d "%~dp0"
set "APP_MODE=offline"
python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8502
pause
