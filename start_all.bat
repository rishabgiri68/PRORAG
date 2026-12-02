@echo off
echo ========================================================
echo       Launching ProRAG Knowledge Assistant
echo ========================================================
echo.
echo Starting Backend in a separate window...
start "ProRAG Backend" cmd /c "%~dp0start_backend.bat"

timeout /t 2 /nobreak >nul

echo Starting Frontend in a separate window...
start "ProRAG Frontend" cmd /c "%~dp0start_frontend.bat"

echo.
echo ProRAG is running!
echo Backend:  http://127.0.0.1:8000 (Docs: http://127.0.0.1:8000/docs)
echo Frontend: http://127.0.0.1:5173
echo.
pause
