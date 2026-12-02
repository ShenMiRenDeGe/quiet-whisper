@echo off
chcp 65001 >nul
setlocal

echo ============================================
echo   本地一键转写（全程不外发）
echo   音频 -^> 分离人声 -^> Whisper 转写 -^> SRT
echo ============================================
echo.

if "%~1"=="" (
  echo 请把音频文件拖到本 bat 图标上运行。
  echo 或: 本地转写.bat "D:\path\to\audio.flac" zh
  pause
  exit /b 1
)

set "PY=F:\audio-tools\venv\Scripts\python.exe"
set "HF_ENDPOINT=https://hf-mirror.com"

echo [输入] %~1
echo [语言] %~2
echo.

if "%~2"=="" (
  "%PY%" "F:\audio-tools\本地转写.py" "%~1"
) else (
  "%PY%" "F:\audio-tools\本地转写.py" "%~1" --lang %~2
)

echo.
pause
