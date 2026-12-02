@echo off
chcp 65001 >nul
setlocal

echo ============================================
echo   人声分离工具 - 拖入音频文件即可
echo   输出: 同目录下 [原文件名]_vocals.wav (人声)
echo         [原文件名]_no_vocals.wav (伴奏)
echo ============================================
echo.

if "%~1"=="" (
  echo 请把音频文件拖到本 bat 图标上运行。
  echo 也可以命令行: 分离人声.bat "D:\path\to\song.flac"
  pause
  exit /b 1
)

set "PY=F:\audio-tools\venv\Scripts\python.exe"
set "OUT=F:\audio-tools\output"
set "MODEL=htdemucs_ft"
set "HF_ENDPOINT=https://hf-mirror.com"

echo [输入] %~1
echo [模型] %MODEL% (首次运行会下载约 320MB)
echo [输出] %OUT%
echo.
echo 正在分离，CPU 模式，3 分钟歌曲约需 1~3 分钟，请稍候...
echo.

"%PY%" -m demucs -n "%MODEL%" --two-stems vocals --flac -o "%OUT%" "%~1"

if errorlevel 1 (
  echo.
  echo [失败] 分离出错，请把上面的报错提交到项目 issue。
) else (
  echo.
  echo [完成] 结果在 %OUT%\%MODEL%\ 下面
)

echo.
pause
