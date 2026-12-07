@echo off
setlocal
if not defined UE_EDITOR set "UE_EDITOR=D:\UnrealEngine-5.9.0-preview-2\Engine\Binaries\Win64\UnrealEditor.exe"
set "PROJECT=%~dp0ArcaneMissiles.uproject"
set "LEVEL=/Game/ArcaneMissiles/Starwake/Demo/L_Starwake"
if not exist "%UE_EDITOR%" (
  echo Set UE_EDITOR to the full path to UnrealEditor.exe for UE 5.9 Preview 2.
  pause
  exit /b 1
)
if /i "%~1"=="editor" (
  start "Starwake" "%UE_EDITOR%" "%PROJECT%" %LEVEL% -NoSplash -DisablePlugins=Monolith
) else (
  start "Starwake" "%UE_EDITOR%" "%PROJECT%" %LEVEL% -game -windowed -ResX=1280 -ResY=720 -NoSplash -NoScreenMessages -DisablePlugins=Monolith
)
endlocal
