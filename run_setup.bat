@echo off
echo 🤖 BedsideBot Automated Setup
echo ================================

echo.
echo 📦 Running automated setup...
python auto_setup.py

echo.
echo 📖 Opening instructions...
start MAILJET_NEXT_STEPS.txt

echo.
echo ✅ Setup complete! Follow the instructions in the opened file.
pause