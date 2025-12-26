@echo off
echo Testing AI Study Assistant Directly...
echo.

echo Installing required packages...
pip install requests python-dotenv

echo.
echo Running direct AI test...
python test_ai_assistant.py

echo.
echo Test completed. Press any key to continue...
pause > nul