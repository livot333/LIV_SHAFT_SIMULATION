@echo off
set LOCALHOST=%COMPUTERNAME%
if /i "%LOCALHOST%"=="TomasLivora" (taskkill /f /pid 40612)
if /i "%LOCALHOST%"=="TomasLivora" (taskkill /f /pid 37088)
if /i "%LOCALHOST%"=="TomasLivora" (taskkill /f /pid 10860)
if /i "%LOCALHOST%"=="TomasLivora" (taskkill /f /pid 35108)

del /F cleanup-ansys-TomasLivora-35108.bat
