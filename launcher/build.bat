@echo off
rem 重新编译 Figura.exe（需要 .NET Framework 4.x 自带的 csc.exe）
setlocal
cd /d "%~dp0"

set CSC=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe
if not exist "%CSC%" set CSC=%WINDIR%\Microsoft.NET\Framework\v4.0.30319\csc.exe
if not exist "%CSC%" (
  echo 找不到 csc.exe，请确认已安装 .NET Framework 4.x
  pause
  exit /b 1
)

"%CSC%" /nologo /target:winexe /optimize+ ^
  /out:Figura.exe ^
  /win32icon:app.ico ^
  /resource:..\index.offline.html,Figura.page.html ^
  /r:System.Windows.Forms.dll /r:System.dll ^
  Launcher.cs

if errorlevel 1 (
  echo 编译失败
  pause
  exit /b 1
)

echo 已生成 Figura.exe
pause
