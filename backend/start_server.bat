@echo off
echo ========================================
echo 🚀 Starting Face Recognition Server
echo ========================================
echo.
echo This will start the server on all network interfaces
echo so your Raspberry Pi can connect to it.
echo.
echo Press any key to continue...
pause >nul

echo.
echo Starting server...
python run_server.py

echo.
echo Server stopped. Press any key to exit...
pause >nul
