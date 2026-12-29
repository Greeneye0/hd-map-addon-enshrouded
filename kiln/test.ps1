param([string]$Kiln = "C:\Program Files (x86)\Steam\steamapps\common\Enshrouded\kiln")
$ErrorActionPreference = "Stop"
$out = "$(Split-Path $PSScriptRoot)/build/kiln-test"
New-Item $out -ItemType Directory -Force | Out-Null
$runtime = Get-ChildItem "$Kiln/dotnet/shared/Microsoft.NETCore.App/10.*" -Directory | Sort-Object { [version]$_.Name } | Select-Object -Last 1
$compiler = (Get-ChildItem "$env:ProgramFiles/dotnet/sdk/*/Roslyn/bincore/csc.dll" | Sort-Object FullName | Select-Object -Last 1).FullName
$refs = foreach ($name in 'System.Private.CoreLib','System.Runtime','System.Console','System.Collections','System.IO.MemoryMappedFiles','System.Text.RegularExpressions','System.Text.Json','System.Memory','System.ComponentModel.Primitives','System.Runtime.InteropServices') { "/r:$($runtime.FullName)/$name.dll" }
$refs += foreach ($name in 'Api','Client','Ui') { "/r:$Kiln/host/Kiln.$name.dll"; Copy-Item "$Kiln/host/Kiln.$name.dll" $out }
dotnet $compiler /nologo /nostdlib /target:exe /main:WorstMapHD.TestPictures /nullable:enable @refs "/out:$out/TestPictures.dll" "$PSScriptRoot/WorstMapHD.cs" "$PSScriptRoot/TestPictures.cs"
if ($LASTEXITCODE) { throw "test compile failed" }
Set-Content "$out/TestPictures.runtimeconfig.json" ('{"runtimeOptions":{"framework":{"name":"Microsoft.NETCore.App","version":"' + $runtime.Name + '"}}}') -Encoding ascii
& "$Kiln/dotnet/dotnet.exe" "$out/TestPictures.dll"
if ($LASTEXITCODE) { throw "$LASTEXITCODE failed" }
