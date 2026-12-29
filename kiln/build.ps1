param([string]$Kiln = "C:\Program Files (x86)\Steam\steamapps\common\Enshrouded\kiln")
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot
$version = (Get-Content "$PSScriptRoot/kiln.mod.json" -Raw | ConvertFrom-Json).version
$out = "$root/build/kiln"
New-Item $out -ItemType Directory -Force | Out-Null
$runtime = (Get-ChildItem "$Kiln/dotnet/shared/Microsoft.NETCore.App/10.*" -Directory | Sort-Object { [version]$_.Name } | Select-Object -Last 1).FullName
if (!$runtime) { throw "Kiln .NET 10 runtime not found" }
$compiler = (Get-ChildItem "$env:ProgramFiles/dotnet/sdk/*/Roslyn/bincore/csc.dll" | Sort-Object FullName | Select-Object -Last 1).FullName
$refs = foreach ($name in 'System.Private.CoreLib','System.Runtime','System.Collections','System.IO.MemoryMappedFiles','System.Text.RegularExpressions','System.Text.Json','System.Memory','System.ComponentModel.Primitives','System.Runtime.InteropServices') { "/r:$runtime/$name.dll" }
$refs += foreach ($name in 'Api','Client','Ui') { "/r:$Kiln/host/Kiln.$name.dll" }
dotnet $compiler /nologo /nostdlib /target:library /nullable:enable /optimize /deterministic @refs "/out:$out/WorstMapHD.dll" "$PSScriptRoot/WorstMapHD.cs"
if ($LASTEXITCODE) { throw "Kiln controls compile failed" }
$manifest = Get-Content "$PSScriptRoot/kiln.mod.json" -Raw | ConvertFrom-Json

$manifest | ConvertTo-Json | Set-Content "$out/kiln.mod.json" -Encoding ascii
if (Test-Path "$out/previews") { Remove-Item "$out/previews" -Recurse }
Copy-Item "$PSScriptRoot/previews" -Destination $out -Recurse
Copy-Item -LiteralPath "$PSScriptRoot/launcher-icon.png" -Destination "$out/launcher-icon.png" -Force
Copy-Item -LiteralPath "$PSScriptRoot/mod-icon.png" -Destination "$out/mod-icon.png" -Force
python "$PSScriptRoot/package.py"
if ($LASTEXITCODE) { throw "HD packaging failed" }
