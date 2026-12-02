@echo off
chcp 65001 >nul
setlocal

echo ============================================
echo   quiet-whisper 一键安装
echo   自动创建环境 + 安装依赖 + 配置国内镜像
echo ============================================
echo.

cd /d "%~dp0"

set "PY_EXE="
for %%P in ("%LOCALAPPDATA%\Programs\Python\Python312\python.exe" "%PROGRAMFILES%\Python312\python.exe" "C:\Python312\python.exe" "%LOCALAPPDATA%\Programs\Python\Python313\python.exe") do (
  if exist %%P set "PY_EXE=%%~P"
)
if not defined PY_EXE (
  where python >nul 2>nul && set "PY_EXE=python"
)
if not defined PY_EXE (
  echo [错误] 没找到 Python 3.12。请先安装 Python 3.12 并勾选 "Add to PATH"。
  echo         https://www.python.org/downloads/release/python-31210/
  pause
  exit /b 1
)

echo [1/4] 使用 Python: %PY_EXE%
%PY_EXE% --version

echo.
echo [2/4] 创建虚拟环境 venv ...
if exist "venv\Scripts\python.exe" (
  echo       已存在，跳过。
) else (
  %PY_EXE% -m venv venv
  if errorlevel 1 goto :fail
)

echo.
echo [3/4] 安装依赖（首次约 300MB，视网速需几分钟）...
"venv\Scripts\python.exe" -m pip install --upgrade pip
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :fail

echo.
echo [4/4] 完成！模型会在首次运行时自动下载。
echo.
echo ============================================
echo   安装成功
echo   用法：把音频拖到 本地转写.bat 图标上
echo ============================================
pause
exit /b 0

:fail
echo.
echo [失败] 安装出错，请检查网络后重试，或把报错提交到项目 issue。
pause
exit /b 1
