@echo off
title Laundry Ticket App Project Setup
echo Creating LaundryTicketApp project structure...
echo.

:: Base project directory
set BASE=LaundryTicketApp

:: Create main directories
mkdir %BASE%
mkdir %BASE%\backend
mkdir %BASE%\backend\app
mkdir %BASE%\user_mobile_kivy
mkdir %BASE%\admin_mobile_kivy
mkdir %BASE%\admin_web
mkdir %BASE%\scripts
mkdir %BASE%\docs

:: Create backend/app files
echo. > %BASE%\backend\app\main.py
echo. > %BASE%\backend\app\models.py
echo. > %BASE%\backend\app\schemas.py
echo. > %BASE%\backend\app\auth.py
echo. > %BASE%\backend\app\database.py
echo. > %BASE%\backend\app\s3_utils.py
echo. > %BASE%\backend\app\excel_utils.py
echo. > %BASE%\backend\app\otp_utils.py
echo. > %BASE%\backend\app\requirements.txt

:: Create backend start script
echo. > %BASE%\backend\start_server.bat

:: Create user mobile app (Kivy)
echo. > %BASE%\user_mobile_kivy\main.py
echo. > %BASE%\user_mobile_kivy\screens.py
echo. > %BASE%\user_mobile_kivy\requirements.txt

:: Create admin mobile app folder
mkdir %BASE%\admin_mobile_kivy\app
echo. > %BASE%\admin_mobile_kivy\main.py
echo. > %BASE%\admin_mobile_kivy\requirements.txt

:: Create admin web files
echo. > %BASE%\admin_web\index.html
echo. > %BASE%\admin_web\admin.js
echo. > %BASE%\admin_web\style.css

:: Create scripts folder and this batch itself placeholder
echo. > %BASE%\scripts\make_project_structure.bat

:: Create docs
echo. > %BASE%\docs\AWS_deploy_steps.md

echo.
echo ✅ Project structure created successfully in %BASE%!
pause
