# Light copies of the heavy models for both games. Full-detail files: assets\models (and assets\models\web_full for the web's nutcrackers).
# Run it again after changing one of these models, then patch_web.py and a Godot import.
param([string[]]$only)
$b='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $m='C:\BlenderAndAI\assets\models'; $s="$m\slim"; $here=Split-Path $MyInvocation.MyCommand.Path
$jobs=@(
 @('nutcracker_goldfinch_game','.15 merge'), @('nutcracker_red_game','.15 merge'), @('nutcracker_blue_game','.15 merge'),
 @('web_full\green','.26 merge'), @('web_full\red','.26 merge'), @('web_full\blue','.26 merge'),
 @('nutcracker_mini_green','.38'), @('nutcracker_mini_red','.38'), @('nutcracker_mini_blue','.38'), @('nutcracker_mini_guide','.42'), @('scarf_purple','.4'), @('scarf_red','.4'), @('scarf_yellow','.4'),
 @('rat_soldier','.45'), @('teddy_drummer_game','.42'), @('toy_train','.4'), @('plush_yeti','.4'), @('patchwork_rooster','.32'), @('glass_goose','.5'), @('windup_fairy','.5'),
 @('village_kit','.42 only=RealBerry,Bark_Fir,Bark_Apple,Kerb_A,Kerb_B,Kerb_C,Apple_Skin,Wood_Charcoal'),
 @('home_kit','.35 skip=HowardBrass,HowardLens,HowardTeal,PondWater,ReedLeaf,ReedPale,ReedTail,LilyPad,LilyPadOld,LilyPetal,SailCloth,PondStone,PondMoss,Bark_Stump,Bark_Birch,Leaves_Birch,Bark_Poplar,Leaves_Poplar,Wood_FencePost,Wood_FenceRail,Crop_Wheat,Crop_Leaf,Crop_Tops,FarmSoil,CabbageHeart,CarrotRoot,StrawLight,StrawDark,Wood_FarmSignPurple,Wood_FarmSignCream,Wood_FarmSignGreen,FarmSignGrain,WheatHatStraw,YamHatWool,YamHatRim,YamHatLeaf,WheatHatBand,PaintOrange'), @('pass_kit','.5 skip=PassGround,Mountain,Snow,Trodden,StreamWater,BannerPurple,BannerGreen,BannerGold small=pass_ground:2048'), @('station_kit','.5 small=ridge:2048'), @('forest_kit','.5 only=ShroomDot,Bark_Dead,Bark_Apple,CapTeal,CapViolet'),
 @('forest_inside','.4 only=ShroomDot,CapTeal,CapViolet,GillTeal,GillViolet,Rock,StatueStone,OldBrass'))
if($only){ $jobs=@($jobs | ?{ $only -contains (Split-Path $_[0] -Leaf) }) }
New-Item -ItemType Directory -Force $s | Out-Null
for($i=0;$i -lt $jobs.Count;$i+=5){
  $run=foreach($j in $jobs[$i..([Math]::Min($i+4,$jobs.Count-1))]){ $n=Split-Path $j[0] -Leaf
    Start-Process $b -ArgumentList "--background --factory-startup --python `"$here\slim.py`" -- `"$m\$($j[0]).glb`" `"$s\$n.glb`" $($j[1])" -PassThru -NoNewWindow -RedirectStandardOutput "$env:TEMP\slim_$n.txt" -RedirectStandardError "$env:TEMP\slime_$n.txt" }
  $run | Wait-Process }
foreach($j in $jobs){ $n=Split-Path $j[0] -Leaf; $l=Select-String "$env:TEMP\slim_$n.txt" -Pattern '^SLIM'; if($l){$l.Line}else{"FAILED $n"; Get-Content "$env:TEMP\slime_$n.txt" -Tail 6} }
# the scenery goes to the Godot game from here (patch_web.py fetches the web page's copies)
$g='C:\BlenderAndAI\game_versions\v2\godot'
foreach($j in $jobs){ $n=Split-Path $j[0] -Leaf; if($n -in 'home_kit','pass_kit','station_kit','forest_kit'){ Copy-Item "$s\$n.glb" "$g\village\$n.glb" } elseif($n -eq 'forest_inside' -or $n -like 'scarf_*'){ Copy-Item "$s\$n.glb" "$g\$n.glb" } }
& 'C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe' "$here\light_godot.py"      # the models share their pictures
