@echo off
echo ========================================
echo   ShadowMind - Cybersecurity AI Agent
echo ========================================
echo.
echo [1/2] Installing dependencies...
:: Clear proxy settings in case system proxy is not running
set HTTP_PROXY=
set HTTPS_PROXY=
set http_proxy=
set https_proxy=
:: Use PyPI directly instead of mirror
pip install --proxy "" -r requirements.txt -i https://pypi.org/simple/ --trusted-host pypi.org --trusted-host files.pythonhosted.org
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo If pip failed with proxy error, close your proxy/VPN software and try again.
    echo Or manually run: pip install -r requirements.txt
    pause
    exit /b 1
)
echo.
echo [2/2] Starting server...
python main.py
pause
