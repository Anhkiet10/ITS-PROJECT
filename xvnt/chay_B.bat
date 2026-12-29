@echo off
rem Chay phuong an B kem o dem nguoc - tuyen Xo Viet Nghe Tinh
cd /d "%~dp0"
where python >nul 2>nul && (python chay_mo_phong.py B) || (py chay_mo_phong.py B)
pause
