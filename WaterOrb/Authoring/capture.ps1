param([int]$Width=1080,[int]$Rate=60,[double]$Seconds=5.5,[string]$Tag='Master',[ValidateSet('L_BlueHour','L_WaterOrb')][string]$Map='L_BlueHour',[string]$Engine='D:\UnrealEngine-5.9.0-preview-2\Engine')
$ErrorActionPreference='Stop'
$homeDir=(Resolve-Path "$PSScriptRoot\..").Path
$exe=Join-Path $Engine 'Binaries\Win64\UnrealEditor.exe'
$proc=Start-Process -FilePath $exe -ArgumentList @("`"$homeDir\WaterOrb.uproject`"","/Game/WaterOrb/Demo/$Map",'-game','-ModelContextProtocolPort=8114','-RenderOffscreen','-windowed',"-ResX=$Width","-ResY=$Width",'-ForceRes','-ExecCmds="r.ScreenPercentage 140"','-NoSplash','-NoSound','-NoScreenMessages','-NoSaveConfig','-Unattended','-dumpmovie','-benchmark',"-fps=$Rate","-benchmarkseconds=$Seconds","`"-abslog=$homeDir\Saved\$Tag.log`"") -WindowStyle Hidden -PassThru
$proc.WaitForExit()
if($proc.ExitCode -ne 0){throw "Unreal capture failed $($proc.ExitCode)"}
$log = Get-Content -Raw -LiteralPath "$homeDir\Saved\$Tag.log"
if (!$log.Contains("LoadMap: /Game/WaterOrb/Demo/$Map") -or !$log.Contains('Tracing Screenshot') -or $log -match 'LogLoad: Error|Failed to compile Material|LogNiagara\w*: Error') { throw "Invalid render. Inspect $Tag.log" }
Write-Output "Capture $Tag complete"
