$ErrorActionPreference='Stop'
$env:DOTNET_CLI_UI_LANGUAGE='en'
dotnet build bridge -c Release *> evidence/bridge.log
if($LASTEXITCODE){exit 1}
$worker=(Get-Item 'dist/AltFactor-2.0.6-RC4-x64/Plugin/AviUtl2FAT/FAT/AviUtl2FAT.Worker.exe').FullName
$server=(Get-Item bridge/bin/Release/net8.0/bridge.exe).FullName
$prompt='Test the altfactor_rc MCP server. Discover altfactor_rc tools with tool_search if needed. Call mcp__altfactor_rc__get_project_info and mcp__altfactor_rc__get_subtitles once each. Return the count and both Japanese texts in JSON. No other actions, tools, shell or files. If unavailable return UNAVAILABLE.'
foreach($client in 'codex','claude'){
$env:RC_KEY=[guid]::NewGuid().ToString('N')
$p=Start-Process $server -PassThru -WindowStyle Hidden -RedirectStandardOutput "$pwd/evidence/$client-server.log"
try{
Start-Sleep 1
Push-Location evidence/fixture
if($client -eq 'claude'){
$cfg=@{mcpServers=@{altfactor_rc=@{command=$worker;args=@('--mcp',$env:RC_KEY)}}} | ConvertTo-Json -Depth 5 -Compress
$reply=claude -p $prompt --strict-mcp-config --mcp-config $cfg --tools '' --max-turns 4 2>&1
}else{
$cfg='mcp_servers.altfactor_rc={command="'+$worker.Replace('\','/')+'",args=["--mcp","'+$env:RC_KEY+'"],enabled_tools=["get_project_info","get_subtitles"]}'
$reply=codex exec --skip-git-repo-check --ephemeral --sandbox read-only -c $cfg $prompt 2>&1
}
$code=$LASTEXITCODE
$body=$reply | Out-String
$body -split "`n" | Where-Object {$_ -match "mcp:|denied|approval|unavailable|failed|error" -and $_ -notmatch "key|token|secret|command|prompt|Test the"} | ForEach-Object {$_ -replace "[a-fA-F0-9]{20,}","[redacted]"} | Set-Content ../$client-reason.log
[pscustomobject]@{exit=$code;both=$body.Contains('青い空') -and $body.Contains('海と山');unavailable=$body.Contains('UNAVAILABLE');timeout=$body.Contains('timed out');authError=$body.Contains('401');limit=$body.Contains('429');length=$body.Length} | ConvertTo-Json | Set-Content "../$client-check.json"
}finally{Pop-Location; if(!$p.HasExited){$p.Kill()}}
}




