for($i=0;$i -lt 110;$i++){
 $proc=Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object CommandLine -match 'one_worker.py.*rc4-7200'
 if(!$proc){break}
 $id=$proc.ProcessId
 $m=Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory -Filter "Name LIKE 'pid_${id}_%'"
 $g=Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine -Filter "Name LIKE 'pid_${id}_%'"
 if($m){[pscustomobject]@{Time=(Get-Date -Format o);Process=$id;Dedicated=($m|Measure-Object DedicatedUsage -Sum).Sum;Shared=($m|Measure-Object SharedUsage -Sum).Sum;Busiest=($g|Measure-Object UtilizationPercentage -Maximum).Maximum} | Export-Csv evidence/gpu4.csv -Append -NoTypeInformation}
 Start-Sleep 2
}
