param([int]$Count=1,[string]$Run='probe')
$ErrorActionPreference='Stop'
$dir=(Resolve-Path 'work/matrixhost').Path
$env:AF_TEST_DIR=(New-Item "qa/$Run" -Type Directory).FullName
Copy-Item 'work/host tests/input.object' $env:AF_TEST_DIR
Set-Content "$env:AF_TEST_DIR/count" $Count
Copy-Item qa/set10 "$env:AF_TEST_DIR/inputs" -Recurse
Copy-Item qa/matrix.aux2 "$dir/data/Plugin/qa.aux2" -Force
$p=Start-Process "$dir/aviutl2.exe" -WorkingDirectory $dir -WindowStyle Hidden -PassThru
try{
for($i=0;$i -lt 200;$i++){
 Start-Sleep 1
 if($p.HasExited){throw "exit $($p.ExitCode)"}
 if($i -eq 6){$p.Modules|Where-Object ModuleName -Match 'aux2' | ForEach-Object FileName | Set-Content "$env:AF_TEST_DIR/modules"}
 if((Test-Path "$env:AF_TEST_DIR/sdk.log") -and ((Get-Content "$env:AF_TEST_DIR/sdk.log" -Tail 1) -like 'done *')){break}
}
Get-Content "$env:AF_TEST_DIR/sdk.log" -Tail 6
}finally{
 if(!$p.HasExited){$p.Refresh()
 Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class ExitFixture { [DllImport("user32.dll")] public static extern bool PostMessageW(IntPtr hwnd,int msg,IntPtr w,IntPtr l); }'
 if($p.MainWindowHandle){[void][ExitFixture]::PostMessageW($p.MainWindowHandle,16,0,0)};python qa/closefixture.py $p.Id; if(!$p.WaitForExit(10000)){$p.Kill();'forced close'}}
}

