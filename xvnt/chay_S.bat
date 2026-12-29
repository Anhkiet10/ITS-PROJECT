@echo off
rem Chay phuong an S (den kich hoat co san cua SUMO) kem o dem nguoc - kich ban 2
cd /d "%~dp0"
where python >nul 2>nul && (python chay_mo_phong.py S kb2) || (py chay_mo_phong.py S kb2)
pause
