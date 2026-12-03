param(
    [Parameter(Mandatory = $true)][string]$Version,
    [Parameter(Mandatory = $true)][ValidateSet('Github', 'Local')][string]$SourceType,
    [Parameter(Mandatory = $true)][string]$Source,
    [switch]$TestBuild
)

$ErrorActionPreference = 'Stop'
$taskProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$taskExpectedVersion = (Get-Content (Join-Path $taskProjectRoot 'VERSION') -Raw).Trim()
if (-not $TestBuild -and $Version -ne $taskExpectedVersion) {
    throw "VERSION is $taskExpectedVersion; requested build is $Version."
}
if ($Version -notmatch '^\d+\.\d+\.\d+$') {
    throw 'Version must use major.minor.patch.'
}
if (-not $Source) { throw 'Source cannot be empty.' }
if ($SourceType -eq 'Local' -and -not $TestBuild) {
    throw 'Local update sources are allowed only with -TestBuild.'
}
if ($SourceType -eq 'Github' -and $Source -notmatch '^https://github\.com/[^/]+/[^/]+/?$') {
    throw 'Github source must be https://github.com/owner/repository.'
}
if ($SourceType -eq 'Local') {
    $Source = [System.IO.Path]::GetFullPath($Source)
}

$taskPython = Join-Path $taskProjectRoot '.venv\Scripts\python.exe'
$taskVpk = Join-Path $taskProjectRoot '.tools\vpk.exe'
if (-not (Test-Path $taskPython)) { throw 'Missing .venv; install requirements-build.txt first.' }
if (-not (Test-Path $taskVpk)) { throw 'Missing .tools\vpk.exe; install vpk 1.2.161 first.' }

$taskDotnet = (Get-Command dotnet -ErrorAction SilentlyContinue).Source
if (-not $taskDotnet) {
    $taskDotnet = Join-Path $env:USERPROFILE '.dotnet\dotnet.exe'
}
if (-not (Test-Path $taskDotnet)) { throw 'Missing .NET SDK.' }
$env:DOTNET_ROOT = Split-Path $taskDotnet -Parent
$env:DOTNET_ROOT_X64 = $env:DOTNET_ROOT

$taskBuildRoot = Join-Path $taskProjectRoot "build\$Version"
$taskOutputRoot = if ($TestBuild) {
    Join-Path $taskProjectRoot ".codex_tmp\test-artifacts\$Version"
} else {
    Join-Path $taskProjectRoot "artifacts\$Version"
}
foreach ($taskGeneratedPath in @($taskBuildRoot, $taskOutputRoot)) {
    $taskFullPath = [System.IO.Path]::GetFullPath($taskGeneratedPath)
    if (-not $taskFullPath.StartsWith($taskProjectRoot + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to remove path outside project: $taskFullPath"
    }
    if (Test-Path -LiteralPath $taskFullPath) {
        Remove-Item -LiteralPath $taskFullPath -Recurse -Force
    }
}
New-Item -ItemType Directory -Force $taskBuildRoot, $taskOutputRoot | Out-Null

$taskConfig = @{
    source_type = $SourceType.ToLowerInvariant()
    source = $Source
} | ConvertTo-Json -Compress
$taskConfigPath = Join-Path $taskBuildRoot 'release_config.json'
[System.IO.File]::WriteAllText($taskConfigPath, $taskConfig, [System.Text.UTF8Encoding]::new($false))

$taskPyinstallerArgs = @(
    '-m', 'PyInstaller', '--noconfirm', '--clean', '--onedir', '--windowed',
    '--name', 'AdditionPractice',
    '--distpath', (Join-Path $taskBuildRoot 'dist'),
    '--workpath', (Join-Path $taskBuildRoot 'work'),
    '--specpath', $taskBuildRoot,
    '--add-data', "$taskConfigPath;.",
    '--add-data', "$(Join-Path $taskProjectRoot 'VERSION');.",
    '--collect-all', 'velopack',
    (Join-Path $taskProjectRoot 'app.py')
)
& $taskPython @taskPyinstallerArgs
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed with exit code $LASTEXITCODE." }

$taskPackDir = Join-Path $taskBuildRoot 'dist\AdditionPractice'
foreach ($taskRequiredFile in @('AdditionPractice.exe', '_internal\_tkinter.pyd', '_internal\tcl90.dll', '_internal\tcl9tk90.dll', '_internal\release_config.json', '_internal\VERSION')) {
    if (-not (Test-Path (Join-Path $taskPackDir $taskRequiredFile))) {
        throw "PyInstaller output is incomplete: $taskRequiredFile"
    }
}
$taskPackArgs = @(
    'pack', '--packId', 'AIProgramDesign.AdditionPractice',
    '--packVersion', $Version,
    '--packDir', $taskPackDir,
    '--mainExe', 'AdditionPractice.exe',
    '--packTitle', '加法小勇士',
    '--runtime', 'win-x64',
    '--outputDir', $taskOutputRoot,
    '--noPortable'
)
if ($SourceType -eq 'Local') {
    $taskPackArgs += @('--shortcuts', 'None')
}
$taskNotesPath = Join-Path $taskProjectRoot "RELEASE_NOTES_v$Version.md"
if (Test-Path $taskNotesPath) {
    $taskPackArgs += @('--releaseNotes', $taskNotesPath)
}
& $taskVpk @taskPackArgs
if ($LASTEXITCODE -ne 0) { throw "vpk pack failed with exit code $LASTEXITCODE." }

Get-ChildItem -LiteralPath $taskOutputRoot -File | Select-Object Name, Length, FullName
