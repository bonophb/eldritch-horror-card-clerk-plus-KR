@echo off
chcp 65001 > nul
echo ====================================================
echo  엘드리치 호러 Card Clerk+ 용어집 반영 도구
echo ====================================================
echo.
python "%~dp0update_glossary.py" %*
echo.
pause
