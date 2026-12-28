@echo off
setlocal EnableExtensions DisableDelayedExpansion
title Ridgebound ^| Habitat 06
pushd "%~dp0" || exit /b 1
set "ROOT=%CD%"
set "PROJECT=%ROOT%\Ridgebound.uproject"
set "UE=%UE_5_8_ROOT%"
if not exist "%PROJECT%" goto incomplete
if not exist "Worlds\Habitat\Botany.png" goto incomplete
if not exist "Worlds\Habitat\Flow_N.png" goto incomplete
for %%I in (0 1 2 3) do if not exist "Content\Traverse\Area%%I.bin" goto incomplete
if not exist "Tools\surfaces.py" goto incomplete
if not exist "Content\S5Drive\Asterion.rbm" goto incomplete
for %%V in (Vale Roam Brink Drift Cirque Regent Dune Summit Skarn Larch Timber Cistern Talus) do if not exist "Content\S5Drive\%%V.rbm" goto incomplete
if defined UE goto check
for %%F in ("%ProgramFiles%\Epic Games\UE_5.8" "D:\Epic Games\UE_5.8" "D:\Program Files\Epic Games\UE_5.8" "D:\UE_5.8" "E:\Epic Games\UE_5.8") do if exist "%%~F\Engine\Binaries\Win64\UnrealEditor.exe" set "UE=%%~F"
if defined UE goto check
for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul') do set "UE=%%B"
if defined UE goto check
:ask
echo Enter the UE 5.8 install folder, for example D:\Epic Games\UE_5.8
set "UE="
set /p "UE=UE 5.8 folder (blank to quit): "
if not defined UE goto done
set "UE=%UE:"=%"
:check
if not exist "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" goto ask
if not exist "%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" goto ask
if not exist "%UE%\Engine\Build\BatchFiles\Build.bat" goto ask
findstr /R /C:"MajorVersion.*: *5," "%UE%\Engine\Build\Build.version" >nul || goto wrong
findstr /R /C:"MinorVersion.*: *8," "%UE%\Engine\Build\Build.version" >nul || goto wrong
echo Engine "%UE%"
echo.
echo    1    Build and drive
echo    2    Build and open editor - press Play
echo    3    Build and run engine automation tests
echo    4    Package a Windows development game
echo    5    Exit
choice /c 12345 /n /m "Choose 1-5: "
set "ACTION=%errorlevel%"
if "%ACTION%"=="5" goto done
set "RIDGE=0"
set "AREA=0"
set "WORLD_MODE="
if "%ACTION%"=="3" goto ready
if "%ACTION%"=="4" goto ready
echo   1  Asterion S5    2  Vale V5     3  Roam R6
echo   4  Brink C3       5  Drift F4    6  Cirque T7
echo   7  Regent L8      8  Dune G8     9  Summit K4
echo   A  Skarn I2       B  Larch U2    C  Timber C4
echo   D  Cistern F4     E  Talus D4
choice /C 123456789ABCDE /N /M "Vehicle key: "
set /a RIDGE=%errorlevel%-1
echo   1  Blackpine    2  Whitefall    3  Red Mesa    4  Tidewater
choice /C 1234 /N /M "Region: "
set /a AREA=%errorlevel%-1
echo   1  Delivery + winch    2  Free exploration
choice /C 12 /N /M "Mode: "
if errorlevel 2 set "WORLD_MODE=-Explore"
:ready
if not exist "Saved\Transfer" mkdir "Saved\Transfer"
set "LOGS=%ROOT%\Saved\Transfer"
echo [1/3] Compiling editor modules. This may take a while...
call "%UE%\Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development -Project="%PROJECT%" -WaitMutex -NoHotReloadFromIDE >"%LOGS%\Build.log" 2>&1
if errorlevel 1 goto failed
cd /d "%ROOT%"
echo [2/3] Importing textures and creating materials. Wait for completion...
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJECT%" -run=pythonscript -script="%ROOT%\Tools\prepare_material.py" -unattended -nop4 -nosplash -stdout -FullStdOutLogOutput -nullrhi >"%LOGS%\Surfaces.log" 2>&1
if errorlevel 1 goto failed
if not exist "Content\Ridgebound\M_Trail.uasset" goto failed
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJECT%" -ExecutePythonScript="%ROOT%\Tools\ue_blackpine_kit.py" -unattended -nop4 -nosplash -stdout -FullStdOutLogOutput -nullrhi >"%LOGS%\BlackpineKit.log" 2>&1
if errorlevel 1 goto failed
if not exist "Content\Ridgebound\Habitat2\Blackpine\Kit\BP_33_0.uasset" goto failed
for %%I in (Plain Dirt Moss Wood Granite Deck Gravel Sludge Needles Stream Lacquer Windshield AlloyMetal Rubber HeadLamp TailLamp Rut) do if not exist "Content\Ridgebound\Look06\M_RB_%%I.uasset" goto failed
for %%I in (01 02 03 04 05 06 07) do for %%K in (diff nor_dx rough) do if not exist "Content\Ridgebound\Look06\T_RB_%%I_%%K.uasset" goto failed
if not exist "Content\Ridgebound\Look06\T_RB_08_diff.uasset" goto failed
if not exist "Content\Ridgebound\Look06\T_RB_09_nor_dx.uasset" goto failed
for %%I in (00 01 02 03) do for %%K in (Dirt Moss) do if not exist "Content\Ridgebound\Habitat06_%%I\M_RB_%%K.uasset" goto failed
for %%I in (Body Glass Lens Rear Front) do if not exist "Content\Ridgebound\S5_02\M_S5_%%I.uasset" goto failed
for %%V in (Vale Roam Brink Drift Cirque Regent Dune Summit Skarn Larch Timber Cistern Talus) do for %%I in (Body Glass Lens Rear Front) do if not exist "Content\Ridgebound\Fleet\%%V\M_S5_%%I.uasset" goto failed
if "%ACTION%"=="4" goto package
if "%ACTION%"=="3" goto test
if "%ACTION%"=="2" goto editor
echo [3/3] Starting field trial. Wait for shader compilation...
"%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%PROJECT%" /Engine/Maps/Entry -game -Fleet=%RIDGE% -TerrainID=%AREA% %WORLD_MODE% -windowed -ResX=1600 -ResY=900 -log
if errorlevel 1 goto failed
goto done
:editor
echo [3/3] Opening Unreal Editor. Press Play to generate the forest.
"%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%PROJECT%" -Fleet=%RIDGE% -TerrainID=%AREA% %WORLD_MODE%
if errorlevel 1 goto failed
goto done
:test
set "REPORT=%ROOT%\Saved\Acceptance\Run_%RANDOM%_%RANDOM%"
echo [3/3] Running automation. See "%REPORT%"
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJECT%" -unattended -nop4 -nullrhi -nosplash -nosound -stdout -FullStdOutLogOutput -ExecCmds="Automation RunTests Ridgebound.Blackpine.Acceptance" -TestExit="Automation Test Queue Empty" -ReportExportPath="%REPORT%" >"%LOGS%\Tests.log" 2>&1
if errorlevel 1 goto failed
if not exist "%REPORT%\index.json" goto failed
echo Read the results in "%REPORT%\index.json"
pause
goto done
:package
set "OUT=%ROOT%\Saved\Packages\Win_%RANDOM%_%RANDOM%"
if exist "%OUT%" goto failed
echo [3/3] Cooking and packaging for Windows. Wait for completion...
call "%UE%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%PROJECT%" -noP4 -unattended -platform=Win64 -clientconfig=Development -target=Ridgebound -map=/Engine/Maps/Entry -build -cook -stage -pak -package -archive -archivedirectory="%OUT%" -utf8output >"%LOGS%\Package.log" 2>&1
if errorlevel 1 goto failed
if not exist "%OUT%\Windows\Ridgebound.exe" goto failed
echo Packaged. Keep the entire folder "%OUT%"
pause
goto done
:wrong
echo This engine is not UE 5.8. Choose its installation folder.
goto ask
:incomplete
echo Extract the complete ZIP before starting. Keep the original folder structure.
goto failed
:failed
echo Operation failed. Inspect "%ROOT%\Saved\Transfer" and "%ROOT%\Saved\Logs".
pause
popd
exit /b 1
:done
popd
exit /b 0
