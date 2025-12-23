@echo off
echo ====================================================================
echo Starting local Python server...
echo ====================================================================
start "Python Server" /B python app.py

echo.
echo ====================================================================
echo Starting ngrok tunnel to expose port 5000...
echo ====================================================================
echo.
echo Your public URL will appear below.
echo Share this URL with others. It will be active as long as this
echo window remains open.
echo.
.\ngrok.exe http 5000
