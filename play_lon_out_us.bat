@echo off
setlocal EnableDelayedExpansion

set "APP_NAME=LoN"
set "PATH_OUT=!APP_NAME!_out"
set "PATH_JAM=!PATH_OUT!\bin\!APP_NAME!.jam"

if not exist "!PATH_JAM!" (
	echo Cannot find !PATH_JAM!, run build_lon.bat first
	pause
	exit /b 1
)

call "env.bat" || exit /b 1

start "" "!PATH_DOJA!" ^
	-i "%~dp0\!PATH_JAM!"
