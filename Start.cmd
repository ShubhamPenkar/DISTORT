@echo off
cd /d "%~dp0"
python -m streamlit run app.py --server.address localhost --browser.gatherUsageStats false
pause
