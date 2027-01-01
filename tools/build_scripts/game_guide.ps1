# Makes C:\BlenderAndAI\Game Guide.html again. Run this after adding or changing anything in the game (about half a minute).
#   -Quick = only the words and the page, with the pictures of last time
param([switch]$Quick)
$root='C:\BlenderAndAI'; $keep="$root\assets\guide"; New-Item -ItemType Directory -Force $keep | Out-Null
if(-not $Quick){
  $g="$root\tools\godot\Godot_v4.8-stable_win64_console.exe"
  $jobs=foreach($part in 'things','places','map'){
    $t="$env:TEMP\nc_tests\guide_$part"; robocopy "$root\game_versions\v2\godot" $t /MIR /XD out /NFL /NDL /NJH /NJS | Out-Null; New-Item -ItemType Directory -Force "$t\out" | Out-Null
    Copy-Item "$PSScriptRoot\game_guide_export.gd" "$t\guide_export.gd" -Force
    $p=[IO.File]::ReadAllText("$t\project.godot").Replace('Nutcracker Toy RPG',"NC Guide $part").Replace('Game="*res://game_state.gd"',"Game=`"*res://game_state.gd`"`nGuideExport=`"*res://guide_export.gd`"")
    [IO.File]::WriteAllText("$t\project.godot",$p); $env:NC_PART=$part
    Start-Process $g -ArgumentList '--path',$t,'--resolution','1280x720','--audio-driver','Dummy' -PassThru -NoNewWindow -RedirectStandardOutput "$t\out\log.txt" -RedirectStandardError "$t\out\err.txt"
  }
  $jobs | Wait-Process -Timeout 170 -ErrorAction SilentlyContinue
  foreach($j in $jobs){ if(-not $j.HasExited){ "TIMED OUT"; Stop-Process -Id $j.Id -Force } }
  foreach($part in 'things','places','map'){ $o="$env:TEMP\nc_tests\guide_$part\out"; Get-Content "$o\log.txt","$o\err.txt" | Select-String 'EMPTY|ERROR|DONE' | % { "$part $_" }; if($part -eq 'map'){ Copy-Item "$o\world_map.webp" "$root\game_versions\v2\godot\icons" -Force } else { Copy-Item "$o\*.webp","$o\data.json" $keep -Force } }
}
& 'C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe' -X utf8 "$PSScriptRoot\game_guide.py"
