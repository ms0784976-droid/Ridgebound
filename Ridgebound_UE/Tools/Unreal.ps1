# Win64 development helper. Diagnose is read-only and never starts the editor or installs software.
[CmdletBinding()]
param(
    [Parameter(Position=0)]
    [ValidateSet('Diagnose','Build','Run','Test','Package')]
    [string] $Action = 'Diagnose',
    [string] $EngineRoot = $env:UE_5_8_ROOT
)
$ErrorActionPreference = 'Stop'
$projectDirectory = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$projectFile = Join-Path $projectDirectory 'Ridgebound.uproject'
$materialScript = Join-Path $PSScriptRoot 'prepare_material.py'
$materialFile = Join-Path $projectDirectory 'Content\Ridgebound\M_Trail.uasset'
$programsX86 = [Environment]::GetFolderPath('ProgramFilesX86')

function Get-EngineCandidates {
    if ($EngineRoot) {
        $EngineRoot
        return
    }
    $launcherList = Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
    if (Test-Path -LiteralPath $launcherList -PathType Leaf) {
        try {
            $manifest = Get-Content -LiteralPath $launcherList -Raw -Encoding UTF8 | ConvertFrom-Json
            foreach ($entry in $manifest.InstallationList) {
                if ($entry.AppName -eq 'UE_5.8') { $entry.InstallLocation }
            }
        } catch { Write-Warning 'Could not parse Epic Launcher manifest. Checking other locations.' }
    }
    $epic = Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.8' -ErrorAction SilentlyContinue
    if ($epic.InstalledDirectory) { $epic.InstalledDirectory }
    $custom = Get-Item -LiteralPath 'HKCU:\SOFTWARE\Epic Games\Unreal Engine\Builds' -ErrorAction SilentlyContinue
    if ($custom) {
        foreach ($name in $custom.GetValueNames()) { $custom.GetValue($name) }
    }
    foreach ($disk in Get-PSDrive -PSProvider FileSystem) {
        foreach ($folder in 'Program Files\Epic Games\UE_5.8','Epic Games\UE_5.8','UE_5.8') {
            [IO.Path]::Combine($disk.Root, $folder)
        }
    }
}

function Find-EngineRoot {
    foreach ($candidate in Get-EngineCandidates) {
        if (-not $candidate -or -not (Test-Path -LiteralPath $candidate -PathType Container)) { continue }
        $base = (Resolve-Path -LiteralPath $candidate).Path
        if ((Split-Path -Path $base -Leaf) -eq 'Engine') { $base = Split-Path -Path $base -Parent }
        $versionFile = Join-Path $base 'Engine\Build\Build.version'
        if (-not (Test-Path -LiteralPath $versionFile -PathType Leaf)) { continue }
        try { $version = Get-Content -LiteralPath $versionFile -Encoding UTF8 -Raw | ConvertFrom-Json }
        catch { Write-Warning "Invalid version file $versionFile"; continue }
        if ($version.MajorVersion -eq 5 -and $version.MinorVersion -eq 8) { return $base }
    }
}

function Show-FileStatus([string]$Name, [string]$Path) {
    if ($Path -and (Test-Path -LiteralPath $Path -PathType Leaf)) { Write-Host "$Name  $Path" }
    else { Write-Host "$Name  NOT FOUND" }
}

function Show-Toolchain {
    $vsDirectory = Join-Path $programsX86 'Microsoft Visual Studio\Installer'
    $vsWhere = Join-Path $vsDirectory 'vswhere.exe'
    Show-FileStatus 'Visual Studio Installer' (Join-Path $vsDirectory 'setup.exe')
    $vs = $null
    if (Test-Path -LiteralPath $vsWhere -PathType Leaf) {
        $vs = & $vsWhere -latest -products '*' -version '[17.14,19.0)' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    }
    if ($vs) {
        Write-Host "VS 2022 17.14+ / VS 2026 C++  $vs"
        Get-ChildItem -Path (Join-Path $vs 'VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe') -ErrorAction SilentlyContinue |
            ForEach-Object { Write-Host "MSVC  $($_.FullName)" }
    } else { Write-Host 'VS 2022 17.14+ / VS 2026 C++  NOT DETECTED by vswhere' }
    $kit = (Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows Kits\Installed Roots' -ErrorAction SilentlyContinue).KitsRoot10
    if (-not $kit) { $kit = Join-Path $programsX86 'Windows Kits\10' }
    $sdks = Get-ChildItem -Path (Join-Path $kit 'Include\*\um\Windows.h') -ErrorAction SilentlyContinue
    if ($sdks) {
        foreach ($file in $sdks) { Write-Host "Windows SDK  $($file.Directory.Parent.Name)" }
    } else { Write-Host 'Windows SDK  NOT DETECTED' }
    $launcher = $null
    $command = (Get-ItemProperty -LiteralPath 'Registry::HKEY_CLASSES_ROOT\com.epicgames.launcher\shell\open\command' -ErrorAction SilentlyContinue).'(default)'
    if ($command -match '^(?:"?)(.+?EpicGamesLauncher\.exe)') { $launcher = $Matches[1] }
    if (-not $launcher) {
        foreach ($systemFolder in $programsX86, $env:ProgramFiles) {
            foreach ($arch in 'Win64', 'Win32') {
                $path = Join-Path $systemFolder "Epic Games\Launcher\Portal\Binaries\$arch\EpicGamesLauncher.exe"
                if (Test-Path -LiteralPath $path -PathType Leaf) { $launcher = $path }
            }
        }
    }
    Show-FileStatus 'Epic Games Launcher' $launcher
}

function Invoke-EditorProcess([string]$Program, [string]$CommandLine) {
    # Preserve argument quotes through Windows PowerShell 5.1 and PowerShell 7.
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $Program
    $info.UseShellExecute = $false
    $info.WorkingDirectory = $projectDirectory
    $info.Arguments = $CommandLine
    $info.CreateNoWindow = $true
    $process = [System.Diagnostics.Process]::Start($info)
    try {
        $process.WaitForExit()
        if ($process.ExitCode -ne 0) { throw "$Program failed with exit code $($process.ExitCode)" }
    } finally { $process.Dispose() }
}

$ueRoot = Find-EngineRoot
if ($ueRoot) {
    $buildBatch = Join-Path $ueRoot 'Engine\Build\BatchFiles\Build.bat'
    $uatBatch = Join-Path $ueRoot 'Engine\Build\BatchFiles\RunUAT.bat'
    $editorCmd = Join-Path $ueRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
    $editor = Join-Path $ueRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
}
if ($Action -eq 'Diagnose') {
    Show-FileStatus 'Project' $projectFile
    Show-FileStatus 'Material preparation' $materialScript
    Show-FileStatus 'Generated material' $materialFile
    if ($ueRoot) {
        Write-Host "Unreal Engine 5.8  $ueRoot"
        Show-FileStatus 'Editor' $editor
        Show-FileStatus 'Commandlet host' $editorCmd
        Show-FileStatus 'Build' $buildBatch
        Show-FileStatus 'UAT' $uatBatch
    } else {
        Write-Host 'Unreal Engine 5.8  NOT FOUND. Supply -EngineRoot pointing to UE_5.8.'
    }
    Show-Toolchain
    return
}
if (-not $ueRoot) { throw 'Unreal Engine 5.8 not found. Use -EngineRoot pointing to UE_5.8.' }
$needed = @($projectFile, $materialScript, $buildBatch, $editorCmd)
if ($Action -eq 'Run') { $needed += $editor }
if ($Action -eq 'Package') { $needed += $uatBatch }
foreach ($path in $needed) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing prerequisite $path" }
}
& $buildBatch RidgeboundEditor Win64 Development "-Project=$projectFile" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -ne 0) { throw "RidgeboundEditor build failed ($LASTEXITCODE)." }

$command = '"{0}" -run=pythonscript -script="{1}" -unattended -nop4 -nosplash -stdout -FullStdOutLogOutput -nullrhi' -f $projectFile, $materialScript.Replace('\','/')
Invoke-EditorProcess $editorCmd $command
$kitScript = Join-Path $PSScriptRoot 'ue_blackpine_kit.py'
$kitCommand = '"{0}" -ExecutePythonScript="{1}" -unattended -nop4 -nosplash -stdout -FullStdOutLogOutput -nullrhi' -f $projectFile,$kitScript.Replace('\','/')
Invoke-EditorProcess $editorCmd $kitCommand
if (!(Test-Path (Join-Path $projectDirectory 'Content\Ridgebound\Habitat2\Blackpine\Kit\BP_33_0.uasset'))) {throw 'Missing Blackpine kit'}
if (-not (Test-Path -LiteralPath $materialFile -PathType Leaf)) { throw "Missing material $materialFile" }

$manifest=Get-Content -LiteralPath (Join-Path $projectDirectory 'SurfaceSource\sets.json') -Raw | ConvertFrom-Json
foreach($item in $manifest.materials) {
    $asset=Join-Path $projectDirectory "Content\Ridgebound\Look06\M_RB_$item.uasset"
    if (-not (Test-Path -LiteralPath $asset -PathType Leaf)) {throw "Missing material $asset. See Saved\Logs"}
}
foreach ($name in 'Body','Glass','Lens','Rear','Front') {
    $asset=Join-Path $projectDirectory "Content\Ridgebound\S5_02\M_S5_$name.uasset"
    if (-not (Test-Path -LiteralPath $asset -PathType Leaf)) {throw "S5 material missing: $asset"}
}
if (-not (Test-Path -LiteralPath (Join-Path $projectDirectory 'Content\S5Drive\Asterion.rbm'))) {throw 'Missing Asterion.rbm'}
if ($Action -eq 'Test') {
    $reports = Join-Path $projectDirectory ('Saved\Acceptance\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    $testCommand = '"{0}" -unattended -nop4 -nullrhi -nosplash -nosound -stdout -FullStdOutLogOutput -ExecCmds="Automation RunTests Ridgebound.Blackpine.Acceptance" -TestExit="Automation Test Queue Empty" -ReportExportPath="{1}"' -f $projectFile, $reports
    Invoke-EditorProcess $editorCmd $testCommand
    $summary = Join-Path $reports 'index.json'
    if (-not (Test-Path -LiteralPath $summary)) { throw "Missing test report $summary" }
    $report = Get-Content -LiteralPath $summary -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($report.failed -ne 0 -or $report.succeeded -lt 1) { throw "Acceptance not verified. See $summary" }
    Write-Host "Engine automation passed. See $summary"
}
if ($Action -eq 'Run') {
    Invoke-EditorProcess $editor ('"{0}" /Engine/Maps/Entry -game -windowed -ResX=1440 -ResY=810 -nosplash' -f $projectFile)
}
if ($Action -eq 'Package') {
    $destination = Join-Path $projectDirectory ('Saved\Packages\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    if (Test-Path -LiteralPath $destination) { throw "Archive already exists at $destination" }
    $options = @('BuildCookRun', "-project=$projectFile", '-noP4', '-unattended', '-platform=Win64',
        '-clientconfig=Development', '-target=Ridgebound', '-map=/Engine/Maps/Entry', '-build', '-cook',
        '-stage', '-pak', '-package', '-archive', "-archivedirectory=$destination", '-utf8output')
    & $uatBatch @options
    if ($LASTEXITCODE -ne 0) { throw "BuildCookRun failed ($LASTEXITCODE)." }
    if (-not (Get-ChildItem -LiteralPath $destination -Recurse -File -Filter 'Ridgebound.exe')) {
        throw "Could not find Ridgebound.exe in $destination"
    }
    Write-Host "Win64 Development archive  $destination"
}
