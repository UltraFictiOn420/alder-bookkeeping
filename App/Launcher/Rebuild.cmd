@echo off
setlocal
cd /d "%~dp0"
"%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:exe /platform:x64 /optimize+ /debug- /reference:System.Data.dll /reference:System.Windows.Forms.dll /out:"SageReader.exe" SageReader.cs
if errorlevel 1 exit /b 1
"%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:exe /platform:x64 /optimize+ /debug- /out:"RateReader.exe" RateReader.cs
if errorlevel 1 exit /b 1
"%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /target:winexe /platform:x64 /optimize+ /debug- /win32icon:"Alder.ico" /reference:System.Windows.Forms.dll /reference:System.Drawing.dll /out:"..\..\Alder Books.exe" Launcher.cs
exit /b %errorlevel%
