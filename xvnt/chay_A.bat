@echo off
rem Chay phuong an A kem o dem nguoc - tuyen Xo Viet Nghe Tinh
cd /d "%~dp0"
where python >nul 2>nul && (python chay_mo_phong.py A) || (py chay_mo_phong.py A)
pause
