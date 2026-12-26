$sp='C:\BlenderAndAI\tools\build_scripts'
$v2='C:\BlenderAndAI\game_versions\v2\godot'; $g='C:\BlenderAndAI\tools\godot\Godot_v4.8-stable_win64_console.exe'
# a copy of the real save, only read
Copy-Item "$env:APPDATA\Godot\app_userdata\Nutcracker Toy RPG\save.json" "$sp\old_save.json" -Force
$env:NC_OLD="$sp\old_save.json"
$procs=foreach($part in 'play','rules'){
  $t="$sp\gc_$part"
  robocopy $v2 $t /E /NFL /NDL /NJH /NJS | Out-Null
  New-Item -ItemType Directory -Force "$t\shots" | Out-Null
  Copy-Item "C:\BlenderAndAI\tools\build_scripts\driver_goose.gd" "$t\test_driver.gd" -Force
  $p=[IO.File]::ReadAllText("$t\project.godot").Replace('Nutcracker Toy RPG',"NC Craft $part").Replace('Game="*res://game_state.gd"',"Game=`"*res://game_state.gd`"`nTestDriver=`"*res://test_driver.gd`"")
  [IO.File]::WriteAllText("$t\project.godot",$p)
  Remove-Item "$env:APPDATA\Godot\app_userdata\NC Craft $part\save.json" -ErrorAction Ignore
  $env:NC_PART=$part
  $a=@('--path',$t,'--fixed-fps','60','--resolution','1280x720'); if($part -ne 'play'){$a+='--headless'}
  Start-Process $g -ArgumentList $a -PassThru -NoNewWindow -RedirectStandardOutput "$sp\o_$part.txt" -RedirectStandardError "$sp\e_$part.txt"
}
$procs | Wait-Process -Timeout 100 -ErrorAction SilentlyContinue
foreach($p in $procs){ if(-not $p.HasExited){ "TIMED OUT pid $($p.Id)"; Stop-Process -Id $p.Id -Force } }
foreach($part in 'play','rules'){ "=== $part"; Get-Content "$sp\o_$part.txt" | Select-Object -Skip 2 -First 45; Get-Content "$sp\e_$part.txt" -TotalCount 20 }
exit 0

