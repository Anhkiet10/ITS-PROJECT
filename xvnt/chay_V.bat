@echo off
rem Chay phuong an V (den ban kich hoat co phoi hop, vong tu duong ngang) kem o dem nguoc - kich ban 2
rem Doi kb2 thanh kb1..kb4 de xem kich ban khac
cd /d "%~dp0"
where python >nul 2>nul && (python chay_mo_phong.py V kb2) || (py chay_mo_phong.py V kb2)
pause
