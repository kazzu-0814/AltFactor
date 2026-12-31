$env:DOTNET_CLI_UI_LANGUAGE='en'
dotnet test -c Release *> evidence/tests.log
dotnet list AviUtl2FAT.sln package --vulnerable --include-transitive *>evidence/nuget.log
foreach($f in 'runtime/python','python'){
Push-Location $f
python -m unittest discover -s tests *> "$PSScriptRoot/evidence/$(if($f -eq 'python'){'extra'}else{'runtime'}).log"
Pop-Location
}
