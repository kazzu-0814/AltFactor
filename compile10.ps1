foreach($mode in @('/DOffline','/DOnline')){
 & "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" /Qp $mode release/RC10.iss *> "evidence/$($mode.Substring(2)).log"
 if($LASTEXITCODE){Get-Content "evidence/$($mode.Substring(2)).log" -Tail 5;exit 1}
}

