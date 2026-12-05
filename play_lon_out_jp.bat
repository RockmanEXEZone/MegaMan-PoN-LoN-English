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

start "" "tools\locale_emulator\LEProc.exe" ^
	-runas ad1a7fe1-4f95-45ba-b563-9ba60c3642d3 ^
	"!PATH_DOJA!" ^
	-i "%~dp0\!PATH_JAM!"
