@echo off
rem Mo giao dien so sanh phuong an (trinh duyet se tu mo). Dong cua so nay de tat giao dien.
cd /d "%~dp0"
rem Bo qua cau hoi email cua Streamlit o lan chay dau tien
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
  mkdir "%USERPROFILE%\.streamlit" 2>nul
  (echo [general]& echo email = "") > "%USERPROFILE%\.streamlit\credentials.toml"
)
where python >nul 2>nul && (python -m streamlit run giao_dien.py) || (py -m streamlit run giao_dien.py)
pause
