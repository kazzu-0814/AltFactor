$v=New-Object -ComObject SAPI.SpVoice
foreach($l in 'ja','en'){
$v.Voice=$v.GetVoices().Item([int]($l -eq 'en'))
$s=New-Object -ComObject SAPI.SpFileStream
$s.Open("$pwd\evidence\$l.wav",3,$false)
$v.AudioOutputStream=$s
$sentence=if($l -eq 'ja'){'今日は青い空が広がっています。公園で動画を撮影します。'}else{'The sky is blue today. We will record a video in the park.'}
$sentence | Set-Content evidence/$l.txt
[void]$v.Speak($sentence)
$s.Close()
}
