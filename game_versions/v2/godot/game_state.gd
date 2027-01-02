extends Node
## Autoload "Game": the numbers behind the RPG. One shared level and health for the
## nutcrackers, the toys you have collected, and the save file.
## To add a creature: add an entry to SPECIES (and its .glb). To tune the game: edit the numbers here.

signal changed                        ## level, XP, health or toys changed
signal used_up(text: String)          ## the birdseed or the pepper spray has worked for as long as it does
signal levelled_up(level: int)

const Map := preload("res://village/village_map.gd")
const FILES := 3                       ## save files: save.json, save_2.json and save_3.json

## Base stats at level 1, then what each level adds ("up"). All three nutcrackers are the same.
##   hp = health, atk = damage dealt, def = damage shrugged off,
##   spd = who goes first, and getting away from a battle, luck = chance of a big hit, and of dodging those with less luck,
##   charm = makes the boosts for toys of one type stronger.
## "type" = the one material it counts as (see MATERIALS), or "owner" for those who own toys. What types do: see BEATS and TEAM.
## "cost" = the scrap needed to build one, main material first (that is the one it always drops).
## "gold" = an opponent: beating it pays this much, and a bit more for its level and toys. Wild toys pay none.
## No "cost" = an enemy you can't build. Those who own toys leave nothing but gold, and neither do the toys they bring.
const SPECIES := {
	"nutcracker": {"name": "Nutcracker", "type": "owner", "role": "All-rounder", "hp": 30, "atk": 8, "def": 5, "spd": 5, "luck": 4, "charm": 3,
		"special": "crunch", "up": {"hp": 4, "atk": 1.5, "def": 1, "spd": 1, "luck": 0.4, "charm": 0.2}},
	"rat": {"name": "Rat Soldier", "type": "owner", "role": "Soldier", "hp": 22, "atk": 7, "def": 3, "spd": 6, "luck": 3, "charm": 2, "chases": true, "xp": 8, "gold": 8,
		"scene": "res://rat_soldier.glb", "scale": 1.0, "center_z": 0.0, "walk": 0.4, "hit_t": 0.58,
		"special": "thrust", "up": {"hp": 3, "atk": 1.4, "def": 0.8, "spd": 1, "luck": 0.3, "charm": 0.1}},
	# the rat soldiers' boss, in their hideout (village/hideout.gd)
	"rat_captain": {"name": "Lieutenant Rind", "title": "Rat Lieutenant Rind", "type": "owner", "role": "Rat Lieutenant", "hp": 24, "atk": 7, "def": 4, "spd": 6, "luck": 4, "charm": 5, "chases": false, "xp": 12, "gold": 26,
		"scene": "res://rat_captain.glb", "scale": 1.18, "center_z": 0.0, "walk": 0.4, "hit_t": 0.58, "top": 1.4,
		"special": "thrust", "up": {"hp": 3.2, "atk": 1.4, "def": 0.9, "spd": 1, "luck": 0.3, "charm": 0.2}},
	# a denizen who battles for fun ("friendly", see village/friends.gd): pays gold only the first time. "shot_fx" = the sound of the throw
	"friend": {"name": "Marbles", "type": "owner", "role": "Toy collector", "hp": 22, "atk": 6, "def": 4, "spd": 6, "luck": 6, "charm": 5, "chases": false, "friendly": true, "xp": 8, "gold": 8,
		"scene": "res://friend.glb", "scale": 6.99, "center_z": 0.0, "walk": 0.55, "hit_t": 0.34, "top": 1.5, "shot": "TossMarble", "shot_fx": "swing",
		"special": "lucky_marble", "up": {"hp": 3, "atk": 1.3, "def": 0.8, "spd": 1, "luck": 0.4, "charm": 0.3}},
	# paces behind Clock Repair, and sneezes at everybody at once
	"pepper": {"name": "Peppercorn", "type": "owner", "role": "Deep thinker", "hp": 24, "atk": 7, "def": 4, "spd": 5, "luck": 4, "charm": 4, "chases": false, "friendly": true, "xp": 8, "gold": 10,
		"scene": "res://peppercorn.glb", "scale": 7.6, "center_z": 0.0, "walk": 0.55, "hit_t": 0.34, "top": 1.6,
		"special": "big_sneeze", "up": {"hp": 3, "atk": 1.4, "def": 0.8, "spd": 1, "luck": 0.3, "charm": 0.2}},
	# leads a band of toys, and practices with them out in the woods; at her sign they all play at once
	"viola": {"name": "Viola", "type": "owner", "role": "Bandleader", "hp": 20, "atk": 4, "def": 4, "spd": 6, "luck": 5, "charm": 6, "chases": false, "friendly": true, "xp": 8, "gold": 12,
		"scene": "res://viola.glb", "scale": 7.4, "center_z": 0.0, "walk": 0.55, "hit_t": 0.34, "top": 1.6,
		"special": "downbeat", "up": {"hp": 2.5, "atk": 1, "def": 0.8, "spd": 1, "luck": 0.3, "charm": 0.3}},
	"train": {"name": "Toy Train", "type": "wood", "role": "Tough", "hp": 30, "atk": 5, "def": 7, "spd": 2, "luck": 2, "charm": 3, "rarity": "Common", "cost": {"wood": 2, "tin": 1}, "chases": false, "xp": 6,
		"scene": "res://toy_train.glb", "scale": 0.6, "center_z": 0.43, "walk": 0.35, "hit_t": 0.2,
		"special": "steam", "up": {"hp": 5, "atk": 1.1, "def": 1.4, "spd": 0.4, "luck": 0.2, "charm": 0.15}},
	# small, quick and fragile; roams wild, and rat soldiers often bring some along
	"windup_rat": {"name": "Wind-up Rat", "type": "tin", "role": "Quick and lucky", "hp": 18, "atk": 6, "def": 2, "spd": 11, "luck": 8, "charm": 3, "rarity": "Common", "cost": {"tin": 2}, "chases": false, "xp": 3,
		"scene": "res://windup_mouse.glb", "scale": 1.0, "center_z": 0.0, "walk": 0.55, "hit_t": 0.2,
		"key": "MouseKey", "wheels": ["MouseWheels_Front", "MouseWheels_Back"],
		"special": "nip", "up": {"hp": 3, "atk": 1.3, "def": 0.6, "spd": 1.7, "luck": 0.8, "charm": 0.2}},
	# hovers on fluttering wings; hits hardest of the toys but can't take much
	"fairy": {"name": "Trumpet Fairy", "type": "paper", "role": "Hard hitter", "hp": 20, "atk": 9, "def": 3, "spd": 6, "luck": 5, "charm": 5, "rarity": "Rare", "cost": {"paper": 3, "tin": 2}, "chases": false, "xp": 6,
		"scene": "res://windup_fairy.glb", "scale": 1.0, "center_z": 0.0, "walk": 0.45, "hit_t": 0.2,
		"key": "FairyKey", "key_axis": Vector3.BACK, "wheels": [], "wings": ["FairyWing_L", "FairyWing_R"], "hover": 0.16,
		"top": 1.0, "shout": "Toot!",
		"special": "high_note", "up": {"hp": 3.5, "atk": 1.9, "def": 0.8, "spd": 1, "luck": 0.5, "charm": 0.2}},
	# soft and slow; soaks up hits and keeps its side going.
	# "drum" = parts that swing to a beat: [part, from, to, sharpness, how much of the swing it keeps when not attacking]
	"bear": {"name": "Teddy Drummer", "type": "plush", "role": "Healer", "hp": 34, "atk": 5, "def": 4, "spd": 3, "luck": 3, "charm": 6, "rarity": "Common", "cost": {"plush": 2, "wood": 1}, "chases": false, "xp": 6,
		"scene": "res://teddy_drummer.glb", "scale": 1.0, "center_z": 0.0, "walk": 0.38, "hit_t": 0.2,
		"drum": [["BearArm_L", Vector3(0.034, 0.16, 0.15), Vector3(-0.044, -0.05, 0.203), 1.6, 1.0], ["BearArm_R", Vector3(0.06, -0.04, 0.187), Vector3(-0.05, 0.11, 0.15), 0.7, 1.0]],
		"top": 0.85, "shout": "Boom!",
		"special": "rally", "up": {"hp": 5.5, "atk": 1.2, "def": 0.9, "spd": 0.5, "luck": 0.3, "charm": 0.25}},
	# bad-tempered: comes after you like the rat soldiers do, and leaves its target too dizzy to hit straight
	"goose": {"name": "Glass Goose", "type": "glass", "role": "Trickster", "hp": 19, "atk": 6, "def": 3, "spd": 9, "luck": 6, "charm": 2, "rarity": "Common", "cost": {"glass": 3, "tin": 1}, "chases": true, "xp": 6,
		"scene": "res://glass_goose.glb", "scale": 1.0, "center_z": 0.0, "walk": 0.5, "hit_t": 0.3,
		"drum": [["GooseNeck", Vector3(0, 1, 0.12), Vector3(0, 0.8, 0.62), 1.0, 0.2], ["GooseWing_L", Vector3(0.39, 0.56, -0.82), Vector3(1, 0.75, -0.45), 1.0, 0.12],
			["GooseWing_R", Vector3(-0.39, 0.56, -0.82), Vector3(-1, 0.75, -0.45), 1.0, 0.12]],
		"top": 0.9, "shout": "HONK!",
		"special": "goose_chase", "up": {"hp": 3.2, "atk": 1.5, "def": 0.7, "spd": 1.3, "luck": 0.6, "charm": 0.1}},
	# light and fast. Its wings swing like the drumsticks do, "pace" times as fast
	"dove": {"name": "Paper Dove", "type": "paper", "role": "Quick messenger", "hp": 22, "atk": 7, "def": 3, "spd": 10, "luck": 5, "charm": 5, "rarity": "Common", "cost": {"paper": 2}, "chases": false, "xp": 3,
		"scene": "res://paper_dove.glb", "scale": 1.0, "center_z": 0.0, "walk": 0.5, "hit_t": 0.2, "hover": 0.14, "pace": 2.2,
		"drum": [["DoveWing_L", Vector3(0.91, 0.41, 0), Vector3(0.95, -0.3, 0), 1.0, 0.7], ["DoveWing_R", Vector3(-0.91, 0.41, 0), Vector3(-0.95, -0.3, 0), 1.0, 0.7]],
		"top": 0.85, "shout": "Coo!",
		"special": "delivery", "up": {"hp": 3.5, "atk": 1.4, "def": 0.8, "spd": 1.5, "luck": 0.5, "charm": 0.2}},
	# slow but hits hard. Lives in the dark forest; the third rat soldier has one, too (see "brings" in layout.py). "shot" = the part that flies at its target
	"cannon": {"name": "Tin Cannon", "type": "tin", "role": "Slow and strong", "hp": 23, "atk": 7, "def": 4, "spd": 2, "luck": 3, "charm": 2, "rarity": "Uncommon", "cost": {"tin": 3, "wood": 1}, "chases": false, "xp": 6,
		"scene": "res://tin_cannon.glb", "scale": 1.0, "center_z": 0.0, "walk": 0.35, "hit_t": 0.15, "wheels": ["CannonWheels"], "shot": "CannonCork",
		"drum": [["CannonCord", Vector3(0, -0.66, -0.75), Vector3(0, -0.1, -1), 1.0, 0.12]],
		"top": 0.7, "shout": "Bang!",
		"special": "cork", "up": {"hp": 3.8, "atk": 1.5, "def": 0.8, "spd": 0.4, "luck": 0.3, "charm": 0.15}},
	# hits hard and breaks easily; lives only in the dark forest. Rolls on brass cogs; its key turns and its neck and wings swing
	"swan": {"name": "Clockwork Swan", "type": "tin", "role": "Fragile striker", "hp": 16, "atk": 10, "def": 2, "spd": 7, "luck": 5, "charm": 4, "rarity": "Uncommon", "cost": {"tin": 3, "glass": 1}, "chases": false, "xp": 6,
		"scene": "res://clockwork_swan.glb", "scale": 1.1, "center_z": 0.0, "walk": 0.45, "hit_t": 0.25, "key": "SwanKey", "wheels": ["SwanCogs_Front", "SwanCogs_Back"],
		"gears": {"SwanGear1": 1.0, "SwanGear2": -1.5, "SwanGear3": -2.0},      # they turn in its chest, facing forward: how fast, and which way
		"drum": [["SwanNeck", Vector3(0, 1, 0.12), Vector3(0, 0.7, 0.72), 1.0, 0.12], ["SwanWing_L", Vector3(0.25, 0.45, -0.85), Vector3(0.95, 0.75, -0.35), 1.0, 0.14],
			["SwanWing_R", Vector3(-0.25, 0.45, -0.85), Vector3(-0.95, 0.75, -0.35), 1.0, 0.14]],
		"top": 0.95, "shout": "Tick-tock!",
		"special": "swan_song", "up": {"hp": 2.7, "atk": 2.0, "def": 0.5, "spd": 1.0, "luck": 0.5, "charm": 0.2}},
	# made of cogs, and good at everything. Only the great clock's chest has its blueprint (see draw_prize). It strides, levels its needle to strike, and gets stuck for a moment now and then
	"cog_soldier": {"name": "Cog Soldier", "type": "tin", "role": "All-rounder", "hp": 25, "atk": 7, "def": 5, "spd": 6, "luck": 4, "charm": 4, "rarity": "Rare", "cost": {"tin": 4, "wood": 1}, "chases": false, "xp": 6,
		"scene": "res://cog_soldier.glb", "scale": 1.15, "center_z": 0.0, "walk": 0.45, "hit_t": 0.42, "key": "SoldierKey", "key_axis": Vector3.BACK, "gears": {"SoldierGear1": 1.0, "SoldierGear2": -1.4, "SoldierGear3": 1.8},
		"legs": ["SoldierLeg_L", "SoldierLeg_R"], "blade": "SoldierArm_R", "jams": true,
		"top": 0.9, "shout": "Click-clack!",
		"special": "broad_slash", "up": {"hp": 3.9, "atk": 1.5, "def": 1.0, "spd": 0.9, "luck": 0.4, "charm": 0.2}},
	# a pocket watch with wings, quick and easily broken. Its blueprint is in the same chest. Its hands turn, and its chain swings below it
	"watch_fairy": {"name": "Pocket Watch Fairy", "type": "glass", "role": "Quick time-bender", "hp": 21, "atk": 7, "def": 3, "spd": 12, "luck": 7, "charm": 5, "rarity": "Rare", "cost": {"glass": 3, "tin": 2}, "chases": false, "xp": 6,
		"scene": "res://watch_fairy.glb", "scale": 1.1, "center_z": 0.0, "walk": 0.5, "hit_t": 0.25, "hover": 0.16, "wings": ["WatchWing_L", "WatchWing_R"], "gears": {"WatchHour": -0.12, "WatchMinute": -1.4},
		"drum": [["WatchChain", Vector3(-0.2, -1, 0.1), Vector3(0.35, -1, -0.15), 1.0, 0.6]],
		"top": 1.05, "shout": "Time's up!",
		"special": "slow_time", "up": {"hp": 3.2, "atk": 1.4, "def": 0.7, "spd": 1.7, "luck": 0.7, "charm": 0.2}},
	# a stack of letter blocks, sturdy and slow. Uncommon, on the Mountain Pass; Marbles has one, too. Its model has clips of its own for falling apart
	"golem": {"name": "Block Golem", "type": "wood", "role": "Sturdy bruiser", "hp": 25, "atk": 7, "def": 5, "spd": 2, "luck": 3, "charm": 4, "rarity": "Uncommon", "cost": {"wood": 4, "paper": 1}, "chases": false, "xp": 6,
		"scene": "res://block_golem.glb", "scale": 1.25, "center_z": 0.0, "walk": 0.35, "hit_t": 0.33, "top": 1.0, "shout": "A-B-C!",
		"special": "collapse", "up": {"hp": 4.2, "atk": 1.4, "def": 1.0, "spd": 0.4, "luck": 0.3, "charm": 0.15}},
	# hangs in the air and has no face. Lives in the wood around Lantern Village. Its embers hamper a whole side and go on hurting. Its tassel swings;
	# "glow" = [color, strength] of the light inside it, "folds" = out of action it folds up flat, and its light goes out
	"lantern": {"name": "Paper Lantern", "type": "paper", "role": "Spreads embers", "hp": 22, "atk": 7, "def": 3, "spd": 5, "luck": 4, "charm": 5, "rarity": "Uncommon", "cost": {"paper": 3, "wood": 1}, "chases": false, "xp": 6,
		"scene": "res://paper_lantern.glb", "scale": 1.15, "center_z": 0.0, "walk": 0.4, "hit_t": 0.25, "hover": 0.2, "pace": 0.6, "glow": [Color(1.0, 0.62, 0.28), 1.3], "folds": true,
		"drum": [["LanternTassel", Vector3(-0.22, -1, 0.12), Vector3(0.28, -1, -0.12), 1.0, 0.6]],
		"top": 1.05, "shout": "Fwoosh!",
		"special": "embers", "up": {"hp": 3.7, "atk": 1.4, "def": 0.8, "spd": 0.8, "luck": 0.4, "charm": 0.2}},
	# stands by its friends: its bells mend one of its own side, who then takes half damage. A rare find in the wood around Lantern Village.
	# Four legs: front left, front right, back right, back left; those across from each other go together
	"reindeer": {"name": "Wooden Reindeer", "type": "wood", "role": "Kind protector", "hp": 30, "atk": 6, "def": 6, "spd": 4, "luck": 3, "charm": 6, "rarity": "Rare", "cost": {"wood": 4, "tin": 1}, "chases": false, "xp": 6,
		"scene": "res://wooden_reindeer.glb", "scale": 1.25, "center_z": 0.0, "walk": 0.45, "hit_t": 0.25, "legs": ["ReindeerLeg_FL", "ReindeerLeg_FR", "ReindeerLeg_BR", "ReindeerLeg_BL"], "pace": 0.35,
		"drum": [["ReindeerNeck", Vector3(0, 1, 0.1), Vector3(0, 0.95, 0.42), 1.0, 0.25]],
		"top": 1.15, "shout": "Jingle!",
		"special": "mending_bells", "up": {"hp": 4.6, "atk": 1.3, "def": 1.2, "spd": 0.6, "luck": 0.3, "charm": 0.25}},
	# sewn from patches, with real feathers for a tail and sticks for legs. Only Dill has its blueprint. Hits softly, but its crow makes its whole side hit harder.
	# "crows" = the neck and the beak's lower half, for when it throws its head back
	"rooster": {"name": "Patchwork Rooster", "type": "plush", "role": "Rouses the team", "hp": 30, "atk": 5, "def": 6, "spd": 5, "luck": 4, "charm": 7, "rarity": "Rare", "cost": {"plush": 4, "wood": 1}, "chases": false, "xp": 6,
		"scene": "res://patchwork_rooster.glb", "scale": 1.05, "center_z": 0.0, "walk": 0.45, "hit_t": 0.25, "legs": ["RoosterLeg_L", "RoosterLeg_R"], "pace": 0.5, "crows": ["RoosterNeck", "RoosterJaw"],
		"drum": [["RoosterNeck", Vector3(0, 1, 0.25), Vector3(0, 0.72, 0.8), 1.0, 0.1], ["RoosterWing_L", Vector3(0, -0.1, -1), Vector3(0.85, 0.35, -0.5), 1.0, 0.06],
			["RoosterWing_R", Vector3(0, -0.1, -1), Vector3(-0.85, 0.35, -0.5), 1.0, 0.06]],
		"top": 1.0, "shout": "Doodle-doo!",
		"special": "crow", "up": {"hp": 5.0, "atk": 1.1, "def": 1.2, "spd": 0.7, "luck": 0.35, "charm": 0.3}},
	# looks frightening and only wants a hug. Uncommon, found close to the rat soldiers' hideout. Its long arms close in a hug, and it hides its eyes when it is hit
	"yeti": {"name": "Plush Yeti", "type": "plush", "role": "Gentle giant", "hp": 34, "atk": 6, "def": 4, "spd": 2, "luck": 3, "charm": 6, "rarity": "Uncommon", "cost": {"plush": 4, "paper": 1}, "chases": false, "xp": 6,
		"scene": "res://plush_yeti.glb", "scale": 1.35, "center_z": 0.0, "walk": 0.35, "hit_t": 0.3, "legs": ["YetiLeg_L", "YetiLeg_R"], "hugs": ["YetiArm_L", "YetiArm_R"],
		"top": 1.1, "shout": "Brrr-hug!",
		"special": "big_hug", "up": {"hp": 5.4, "atk": 1.3, "def": 0.8, "spd": 0.4, "luck": 0.3, "charm": 0.25}},
}

## Everyone can do these two. Each species adds one special attack ("special" in SPECIES).
const COMMON: Array[String] = ["bonk", "brace"]

## Damaging moves have "power" (1 = a plain hit). Optional extras:
##   hits = lands this many times, first = goes before slower moves, sure = can't be dodged,
##   pierce = share of the target's Defense ignored, def_too = share of own Defense added to Attack,
##   hurt = this much is added to its power as its own Health runs out,
##   all = hits everyone standing on the other side, two = also hits the one standing nearest to its target,
##   slow = whoever it hits is slowed (see SLOW),
##   shot = fired from where it stands, without walking up,
##   heal = everyone still standing on its own side gets back this share of full health,
##   falls = it falls apart on its target, and sits out the whole next round to put itself back together; the others carry on ("rebuild" = nobody else is left to),
##   dizzy = whoever it hits has this chance to miss with their next attack (1 = always; hug = because they are still being hugged).
##   burn = whoever it hits smolders for this many rounds (see SMOLDER).
## Brace has "guard" instead: half damage this round and a stronger next hit.
## "mend" instead = one of its own side gets back this share of full health, and takes half damage for the rest of the round.
## "rouse" instead = everyone on its own side hits harder for this many rounds, this one included (see ROUSED), and the other side less hard for "rattle" rounds (see RATTLED).
## rest = rounds the move needs to wind back up after use. "note" is what the button says.
const MOVES := {
	"bonk": {"name": "Bonk", "note": "A solid hit", "power": 1.0},
	"brace": {"name": "Brace", "note": "Take half, next hit +50%", "guard": true, "first": true},
	"crunch": {"name": "Crunch", "note": "Big bite, very strong", "power": 1.6, "rest": 3},
	"thrust": {"name": "Spear Thrust", "note": "Goes through Defense", "power": 1.2, "pierce": 0.6, "rest": 3},
	"steam": {"name": "Full Steam", "note": "Defense adds to the hit", "power": 1.0, "def_too": 0.5, "rest": 3},
	"nip": {"name": "Double Nip", "note": "Two quick bites", "power": 0.75, "hits": 2, "rest": 2},
	"high_note": {"name": "High Note", "note": "Hits all of them", "power": 0.6, "all": true, "sure": true, "rest": 3},
	"rally": {"name": "Rally Beat", "note": "Hits and heals your side", "power": 0.8, "heal": 0.15, "rest": 3},
	"goose_chase": {"name": "Wild Goose Chase", "note": "Hard peck, makes dizzy", "power": 1.1, "dizzy": 0.5, "rest": 3},
	"big_hug": {"name": "Big Hug", "note": "Their next attack will miss", "power": 1.1, "dizzy": 1.0, "hug": true, "rest": 3},
	"crow": {"name": "Rallying Crow", "note": "Your side +50%, foes hit half", "rouse": 3, "rattle": 2, "first": true, "rest": 2},
	"mending_bells": {"name": "Mending Bells", "note": "Heals one, who takes half", "mend": 0.4, "first": true, "rest": 3},
	"embers": {"name": "Drifting Embers", "note": "All smolder and get dizzy", "power": 0.3, "all": true, "sure": true, "burn": 3, "dizzy": 0.25, "rest": 4},
	"delivery": {"name": "Special Delivery", "note": "Lands first, never misses", "power": 1.0, "first": true, "sure": true, "rest": 3},
	"cork": {"name": "Cork Shot", "note": "A big shot from afar", "power": 1.5, "shot": true, "rest": 3},
	"broad_slash": {"name": "Broad Slash", "note": "Hits two at once", "power": 0.8, "two": true, "rest": 3},
	"slow_time": {"name": "Slow Time", "note": "Slows them all down", "power": 0.6, "all": true, "sure": true, "slow": true, "rest": 3},
	"swan_song": {"name": "Swan Song", "note": "Stronger the more it's hurt", "power": 1.1, "hurt": 0.9, "rest": 3},
	"collapse": {"name": "Collapse", "note": "Huge, then rebuilds a turn", "power": 2.1, "falls": true, "hit_t": 0.52, "rest": 3},
	"rebuild": {"name": "Rebuild", "note": "Puts itself back together"},
	"big_sneeze": {"name": "Big Sneeze", "note": "Hits all of them", "power": 0.7, "all": true, "sure": true, "rest": 3},
	"downbeat": {"name": "Downbeat", "note": "Hits two, always on time", "power": 0.8, "two": true, "first": true, "sure": true, "rest": 3},
	"lucky_marble": {"name": "Lucky Marble", "note": "Thrown from afar, never misses", "power": 1.2, "shot": true, "sure": true, "rest": 3},
}
const GUARD := 0.5                    ## damage taken while braced
const SLOW := 0.35                    ## added to your chance to dodge the next attack of someone slowed, and to the chance that the next hit on them is a big one
const SMOLDER := 0.04                 ## share of full health that someone smoldering loses at the end of each round
const HURT := 0.7                     ## whoever can mend does so once somebody has less than this share of health left
const ROUSED := 1.5                   ## every hit while a Rallying Crow rings in your ears
const RATTLED := 0.5                  ## and every hit of those it was crowed at
const CHARGED := 1.5                  ## the hit after a brace

const PARTY_MAX := 3                  ## toy slots on each side of a battle

## What each held item does in battle, and its price in gold at the market stall.
const WEAPONS := {
	"Sword": {"price": 20, "atk": 3, "note": "+3 Attack"},
	"Scepter": {"price": 25, "toy_atk": 3, "note": "+3 Attack for your toys"},
	"Candy Cane": {"price": 30, "heal": 0.1, "note": "heals 10% each round"},
}

## Keepsakes from the shop in Minute City, for the nutcrackers only; they wear one at a time.
##   up = added to their stats, toy_heal = share of full health your toys get back each round, toy_xp = your toys earn this many times the XP
const KEEPSAKES := {
	"Old Ribbon": {"price": 20, "up": {"hp": 6}, "note": "+6 Health"},
	"Worn Key": {"price": 20, "up": {"spd": 3}, "note": "+3 Speed"},
	"Lucky Button": {"price": 20, "up": {"luck": 3}, "note": "+3 Luck"},
	"Music Box": {"price": 35, "toy_heal": 0.05, "note": "heals your toys 5% each round"},
	"Name Tag": {"price": 30, "toy_xp": 1.25, "note": "your toys earn 25% more XP"},
}

## Permanent upgrades, earned at big moments in the story: they always work, for all three nutcrackers, and take up no place.
##   from = how you get it (for the Game Guide), model = what turns on the screen when you do (reward.gd)
##   pace = they walk and run this many times as fast (not the Speed stat, which counts in battle)
const UPGRADES := {
	"Roller Skates": {"pace": 1.4, "note": "walk and run 40% faster", "from": "Post, for bringing back his parcel", "model": "res://roller_skates.glb"},
	"Mini-Zeppelin": {"note": "flies you to any place you know", "from": "yourself, built at the rat soldiers' workbench", "model": "res://mini_zeppelin.glb", "whole": true},      # zeppelin.gd
}

## Things you use up. They work in battle (it takes your turn) and from the Bag.
##   price = what the market stall asks for it; without one it can't be bought
##   mend = share of full health it gives back to one of your side (no help for a toy that is out of action)
##   wake = only for a toy that is out of action: gets it up again, with this share of its full health
##   storm = shaken in battle: for so many rounds a blizzard makes the other side miss (see BLIZZARD)
##   seed = only from the Bag: for so many seconds rare toys are more likely on all roads (see roll_wild)
##   spray = only from the Bag: for so many seconds wild toys walk away from you (see wild_toy.gd)
##   shop = who sells it, if it is not the market stall: "market" = Barley, in Minute City (who sells what at which counter: "counters" in the map)
##   from = where to find it, if not at the stall (for the Game Guide)
const CONSUMABLES := {
	"Patch Kit": {"price": 8, "mend": 0.25, "note": "restores 25% of one fighter's Health"},
	"Spare Spring": {"wake": 0.25, "note": "gets a knocked-out toy up with 25% Health", "from": "Treasure chests: two in the dark forest, one on the Mountain Pass"},
	"Snow Globe": {"storm": 3, "note": "foes miss 70% for 3 rounds", "from": "A chest hidden where the yetis live, and now and then the great clock's chest"},
	"Pepper Spray": {"price": 10, "shop": "market", "spray": 120, "note": "wild toys walk away from you for 2 minutes", "from": "The Market in Minute City, The Night Light in Lantern Village"},
	"Birdseed": {"price": 12, "shop": "market", "seed": 600, "note": "10 min: rarer toys, and one more on your road", "from": "The Market in Minute City, The Night Light in Lantern Village"},
}
## The other two things Barley sells. They go straight to your scrap: a crate full of who knows what, and a bundle of one material, another one every day.
const CRATE := {"price": 10, "pieces": [4, 7], "lucky": 0.1, "jackpot": 12}      # lucky = the chance that it holds as much as jackpot says
const BUNDLE := {"pieces": [8, 12], "each": 1.5}      # each = gold for one piece
const BLIZZARD := 0.7                 ## the chance that an attack misses in the blizzard of a Snow Globe
const HOLD := 9                       ## the most you can carry of each

## The five toy materials. Toys are built from scrap of these at the workbench.
const MATERIALS := {
	"plush": {"name": "Plush", "color": Color("e58fb1")},
	"glass": {"name": "Glass", "color": Color("35c4d0")},
	"tin": {"name": "Tin", "color": Color("7d93a8")},
	"wood": {"name": "Wood", "color": Color("b07a45")},
	"paper": {"name": "Paper", "color": Color("ecdca4")},
}
## Toy owners (the nutcrackers and the opponents who bring toys) are no material: no strength, no weakness, no team boost.
const OWNER := {"name": "Heirloom", "color": Color("d9a531")}

## Who beats whom: Wood cracks Glass, Glass cuts Paper, Paper wraps up Plush, Plush jams Tin, Tin saws Wood.
const BEATS := {"wood": "glass", "glass": "paper", "paper": "plush", "plush": "tin", "tin": "wood"}
const STRONG := 1.25                  ## damage against the type it beats

## Toys of one type in your party boost each other: for every other toy of its own type beside it, a toy gets
## this share more of one stat, and pays with a bit of another.
const TEAM := {
	"wood": {"up": "def", "more": 0.15, "down": "spd", "less": 0.05},
	"tin": {"up": "atk", "more": 0.15, "down": "luck", "less": 0.05},
	"paper": {"up": "spd", "more": 0.3, "down": "hp", "less": 0.05},
	"plush": {"up": "hp", "more": 0.15, "down": "atk", "less": 0.05},
	"glass": {"up": "luck", "more": 0.5, "down": "def", "less": 0.05},
}
const STAT_NAMES := {"hp": "Health", "atk": "Attack", "def": "Defense", "spd": "Speed", "luck": "Luck", "charm": "Charm"}
const LEVEL_MAX := 50                 ## nobody goes higher, and XP stops counting there
const SHEET_CHANCE := 0.25            ## chance of another instruction sheet, after the sure one from the first win
const SECOND_SCRAP := 0.5             ## chance that a toy of two materials also drops its second one
const ORB_PRICE := 5                  ## gold for one XP orb at the market stall
const OLD_SHEET := 3                  ## blueprints from before they had levels count as this
const TRADE := 3                      ## scrap given for one of another kind

const REGEN := 0.05                   ## share of full health your nutcracker recovers per second outside battle (toys don't: see _process)
const XP_EDGE := 0.05                 ## whoever did damage gets this much more XP for a battle, everybody else this much less (see xp_share)

var level := 1
var xp := 0
var hp := 30.0
var toys: Array[Dictionary] = []      # {species, level, xp, hp}
var party: Array[int] = []            # up to three indexes into toys: the ones that fight beside you
var bag: Array = []                   # the names of the weapons in the bag - filled in by inventory.gd
var weapon := ""                      # the one in use; it goes to whichever nutcracker you play as
var keepsakes: Array[String] = []     # the ones you own
var upgrades: Array[String] = []      # the permanent ones you own
var parcel := false                   # you carry the parcel that the rat soldiers left behind (see village/orders.gd)
var consumables := {}                 ## how many you have of each, by name
var chests: Array[String] = []        ## the treasure chests you have opened, by id (see chests.gd)
var mail := ""                        ## who the letter is for that you carry on Post's rounds
var follow := ""                      ## the quest whose next step stays on screen, "" = none (see quests.gd)
var errand := 0                       ## how far Tin's errand is (see village/errand.gd)
var pass_rat := 0                     ## how often the rat soldier on the mountain road has been beaten: 0 to 2 (see village/pass_rat.gd)
var bundle_day := 0                   ## the day you last bought the market's bundle
var spray_left := 0.0                 ## the same for the pepper spray
var seed_left := 0.0                  ## for how many more seconds the birdseed works
var seed_road := -1                   ## the road it was scattered on, where one toy more roams meanwhile; -1 = none
var wound_day := 0                    ## the day you last wound up the great clock, which fills its chest again (see chests.gd)
var mail_day := 0                     ## the day you got the last one (see today)
var worn := ""                         # the one the nutcrackers wear
var gold := 0                         # earned from opponents, spent in shops
var heard: Array[int] = []            # which of Howard's lessons you have heard
var orders := 0                       # the rat soldiers' letter: 0 = not found, 1 = you carry it, 2 = delivered, 3 = Post has thanked you (see village/orders.gd)
var soldiers: Array[int] = []         # which of the three rat soldiers have been beaten
var pals: Array[String] = []          # friendly opponents beaten at least once (they pay gold only the first time)
var scrap := {}                       # material -> how many
var sheets := {}                      # species -> the levels of its blueprints, best first: a toy is built at the level of its blueprint
var beaten: Array[String] = []        # species beaten at least once
var orbs_taken: Array[int] = []       # which of the market stall's XP orbs are gone
var in_battle := false
var haven := ""                       # the last place of interest you came by: where you wake up after losing a battle ("havens" in the map, see HAVENS in layout.py)
var where := []                       # who you play as and where: [who, x, y, z, heading, sits] (see note_places in character_switcher.gd); empty = where a game begins
var _written := ""                    # what the save file holds, so that nothing is written twice


var file := 0                         # the save file being played, counted from 0


func _ready() -> void:
	var newest := 0                   # begin with the one played last; the main menu can change it
	for n in FILES:
		if FileAccess.file_exists(save_path(n)) and int(FileAccess.get_modified_time(save_path(n))) > newest:
			newest = int(FileAccess.get_modified_time(save_path(n)))
			file = n
	load_game()


func save_path(n: int) -> String:
	return "user://save.json" if n == 0 else "user://save_%d.json" % (n + 1)


## What the main menu says about a save file: {} = empty, ok = false when it can't be read.
func file_info(n: int) -> Dictionary:
	if not FileAccess.file_exists(save_path(n)):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path(n)))
	if not d is Dictionary:
		return {"ok": false, "text": "This save can't be read"}
	var h: Array = d.get("heard", []).map(func(i): return int(i))
	var o := int(d.get("orders", 0))
	var at := "In Pine Block Village"
	if d.get("soldiers", []).size() == 3:
		at = "All three rat soldiers beaten"
	elif o >= 2:
		at = "Dueling the rat soldiers"
	elif o == 1:
		at = "Delivering the letter"
	elif 3 in h and 4 in h:
		at = "At Pine Block Station"
	elif h.size() >= 2:
		at = "On Station Lane East"
	var many: int = d.get("toys", []).size()
	return {"ok": true, "text": "Level %d   -   %d %s   -   %d gold\n%s" % [int(d.get("level", 1)), many, "toy" if many == 1 else "toys", int(d.get("gold", 0)), at]}


var _regen := 0.0

func _process(passed: float) -> void:
	_regen += passed
	if in_battle:
		_regen = 0.0
	if _regen < 0.2:                      # a few times a second is plenty
		return
	var delta := _regen
	_regen = 0.0
	if seed_left > 0.0:
		seed_left = maxf(0.0, seed_left - delta)
		if seed_left == 0.0:
			seed_road = -1
			used_up.emit("The birdseed is all gone.")
	if spray_left > 0.0:
		spray_left = maxf(0.0, spray_left - delta)
		if spray_left == 0.0:
			used_up.emit("The pepper has blown away.")
	var most: float = my_stats().hp
	hp = minf(hp + most * REGEN * delta, most)
	for t in toys:                        # toys only get better in battle or from the bag
		_fit_health(t)


## How much a toy can take depends on who is in the party. One in perfect shape stays so; a hurt one gets nothing for free.
func _fit_health(t: Dictionary) -> void:
	var full: float = toy_stats(t).hp
	t.hp = full if t.hp >= t.get("full", full) else minf(t.hp, full)
	t.full = full


## Who is hurt or out of action, in the party or not; and all of them as good as new (the toy repair shop, village/repairs.gd).
## share = how much of their health whoever mends them can give back; nobody gets worse from it.
func hurt_toys(share := 1.0) -> Array:
	return toys.filter(func(t): return t.hp < toy_stats(t).hp * share - 0.01)


func mend_toys(share := 1.0) -> void:
	for t in toys:
		t.full = toy_stats(t).hp
		t.hp = maxf(t.hp, t.full * share)


## What one of your fighters gets out of a won battle: a little more for whoever did damage, a little less for the rest. Always at least 1 XP of difference.
func xp_share(amount: int, did_damage: bool) -> int:
	return amount + maxi(1, floori(amount * XP_EDGE + 0.0001)) if did_damage else amount - maxi(1, ceili(amount * XP_EDGE - 0.0001))


func stats(species: String, lv: int) -> Dictionary:
	var s: Dictionary = SPECIES[species]
	var out := {}
	for k in STATS:
		out[k] = int(s[k] + s.up[k] * (lv - 1))
	return out


# ---------- quirks: what sets one toy of a kind apart from the next ----------
# Every toy you own has 2 points more and 2 points less somewhere. A point is worth 1 (Health: 3) and makes that stat grow 10% faster or slower.
const STATS: Array[String] = ["hp", "atk", "def", "spd", "luck", "charm"]
const POINT := {"hp": 3, "atk": 1, "def": 1, "spd": 1, "luck": 1, "charm": 1}
const POINT_GROWTH := 0.1

## Points for each of STATS, for example [0, 2, 0, -1, -1, 0]. No stat goes both ways or drops below 1, and what is low to begin with is less likely to drop.
func roll_quirk(species: String) -> Array:
	var points := [0, 0, 0, 0, 0, 0]
	for i in 2:
		points[randi() % STATS.size()] += 1
	for i in 2:
		var odds := PackedFloat32Array()
		for k in STATS.size():
			var base: float = SPECIES[species][STATS[k]]
			odds.append(0.0 if points[k] > 0 or base + (points[k] - 1) * POINT[STATS[k]] < 1.0 else minf(base / 5.0, 1.0))
		points[RandomNumberGenerator.new().rand_weighted(odds)] -= 1
	return points


## Is this a quirk that roll_quirk could have made? (It comes from a file.)
func good_quirk(q) -> bool:
	if not (q is Array and q.size() == STATS.size() and q.all(func(n): return (n is float or n is int) and n == int(n))):
		return false
	var sum := func(s, n): return s + n
	return q.map(func(n): return maxi(int(n), 0)).reduce(sum) == 2 and q.map(func(n): return mini(int(n), 0)).reduce(sum) == -2


## A toy's own stats, before its party changes them.
func own_stats(t: Dictionary) -> Dictionary:
	var s: Dictionary = SPECIES[t.species]
	var out := {}
	for i in STATS.size():
		var k := STATS[i]
		out[k] = maxi(1, int(s[k] + t.quirk[i] * POINT[k] + s.up[k] * (1.0 + t.quirk[i] * POINT_GROWTH) * (t.level - 1) + 0.000001))
	for m in marks_of(t):
		for k in m.get("up", {}):
			out[k] = maxi(out[k] + 1, roundi(out[k] * (1.0 + m.up[k])))
	return out


# ---------- milestones: every ten levels you pick one of two small bonuses for a toy, for good ----------
## up = share of a stat it gets on top, big and dodge = added to those chances, team = its team boosts are this much stronger,
## mends = share of full health it gets back each round, quick = rounds its special is ready sooner, wind = stays up once per battle
const MILESTONES := [
	[{"name": "Fresh Paint", "note": "+10% Health", "up": {"hp": 0.1}}, {"name": "Oiled Joints", "note": "+10% Speed", "up": {"spd": 0.1}}],
	[{"name": "Tight Screws", "note": "+10% Attack", "up": {"atk": 0.1}}, {"name": "Extra Glue", "note": "+10% Defense", "up": {"def": 0.1}}],
	[{"name": "Glitter", "note": "+5% chance of a big hit", "big": 0.05}, {"name": "Polish", "note": "+5% chance to dodge", "dodge": 0.05}],
	[{"name": "Good Company", "note": "Team boosts 10% stronger", "team": 0.1}, {"name": "Spare Parts", "note": "Mends 3% each round", "mends": 0.03}],
	[{"name": "Well Wound", "note": "Special ready a round sooner", "quick": 1}, {"name": "Second Wind", "note": "Stays up once per battle", "wind": 1}],
]
const MILESTONE_EVERY := 10


## The bonuses picked for a toy so far.
func marks_of(t: Dictionary) -> Array:
	var picked: Array = t.get("marks", [])
	return range(picked.size()).map(func(i: int) -> Dictionary: return MILESTONES[i][picked[i]])


## What all of a toy's bonuses of one sort come to.
func perk(t: Dictionary, sort: String) -> float:
	return marks_of(t).reduce(func(sum: float, m: Dictionary) -> float: return sum + m.get(sort, 0.0), 0.0)


## The level of the milestone a toy still has to pick a bonus for, or 0.
func milestone_due(t: Dictionary) -> int:
	var n: int = t.get("marks", []).size()
	return (n + 1) * MILESTONE_EVERY if n < mini(t.level / MILESTONE_EVERY, MILESTONES.size()) else 0


## A toy on the other side: nothing out of the ordinary about it but its milestones. picks = the bonuses its owner chose for it; wild ones have any.
func foe_toy(species: String, lv: int, picks: Array = []) -> Dictionary:
	var t := {"species": species, "level": lv, "quirk": STATS.map(func(_k): return 0), "marks": []}
	while milestone_due(t):
		var n: int = t.marks.size()
		var pick: int = int(picks[n]) if n < picks.size() else randi() % 2
		if MILESTONES[n][pick].has("team"):
			pick = 1 - pick                   # types don't boost each other on that side, so this would do nothing
		t.marks.append(pick)
	return t


func pick_milestone(t: Dictionary, which: int) -> void:
	if milestone_due(t):
		t.marks = t.get("marks", []) + [which]
		save_game()
		changed.emit()


## The nutcrackers' stats, with the keepsake they wear.
func my_stats() -> Dictionary:
	var s := stats("nutcracker", level)
	var up: Dictionary = keepsake().get("up", {})
	for k in up:
		s[k] += up[k]
	return s


## What the worn keepsake does (empty if they wear none).
func keepsake() -> Dictionary:
	return KEEPSAKES.get(worn, {})


## Put a keepsake on, or take it off again.
func wear(n: String) -> void:
	worn = "" if worn == n else n
	hp = minf(hp, my_stats().hp)
	save_game()
	changed.emit()


func buy_keepsake(n: String) -> bool:
	if n in keepsakes or not pay(KEEPSAKES[n].price):
		return false
	keepsakes.append(n)
	save_game()
	changed.emit()
	return true


func buy_consumable(n: String) -> bool:
	if consumables.get(n, 0) >= HOLD or not pay(CONSUMABLES[n].price):
		return false
	consumables[n] = consumables.get(n, 0) + 1
	save_game()
	changed.emit()
	return true


## What you can use in battle.
func battle_goods() -> Array:
	return CONSUMABLES.keys().filter(func(n: String) -> bool: return not for_the_road(n))


## Birdseed and Pepper Spray: they work for a while, out on the roads.
func for_the_road(n: String) -> bool:
	return CONSUMABLES[n].has("seed") or CONSUMABLES[n].has("spray")


## Twice as much lasts twice as long. (For birdseed, battle.gd fills the roads anew.)
func scatter(n: String) -> void:
	consumables[n] -= 1
	seed_left += CONSUMABLES[n].get("seed", 0)
	spray_left += CONSUMABLES[n].get("spray", 0)
	save_game()
	changed.emit()


## Opens a Mystery Crate: {material: n}, or nothing if you can't pay for it.
func buy_crate() -> Dictionary:
	var got := {}
	if not pay(CRATE.price):
		return got
	for i in int(CRATE.jackpot) if randf() < CRATE.lucky else randi_range(CRATE.pieces[0], CRATE.pieces[1]):
		var m: String = MATERIALS.keys().pick_random()
		got[m] = got.get(m, 0) + 1
	_add_scrap(got)
	save_game()
	changed.emit()
	return got


## Today's bundle at the market: {material, n, price}. The date decides, well shaken, so that it is the same wherever you play.
func bundle() -> Dictionary:
	var draw := func(mix: int, of: int) -> int:
		var x: int = (today() + mix) & 0xFFFFFFFF
		for i in 2:
			x = ((x ^ (x >> 16)) * 0x45d9f3b) & 0xFFFFFFFF
		return (x ^ (x >> 16)) % of
	var n: int = BUNDLE.pieces[0] + draw.call(70000, BUNDLE.pieces[1] - BUNDLE.pieces[0] + 1)
	return {"material": MATERIALS.keys()[draw.call(0, MATERIALS.size())], "n": n, "price": roundi(n * BUNDLE.each)}


func buy_bundle() -> bool:
	var b := bundle()
	if bundle_day == today() or not pay(b.price):
		return false
	bundle_day = today()
	_add_scrap({b.material: b.n})
	save_game()
	changed.emit()
	return true


## Would this do somebody any good? For most things: hurt, but not out of action.
func can_use(n: String, health: float, most: float, toy: bool) -> bool:
	if MOVES.has(n):
		return health > 0.0                  # mended by a friend; unhurt, it is still protected
	if CONSUMABLES[n].has("storm") or for_the_road(n):
		return false                         # not for anybody: for the battle
	if CONSUMABLES[n].has("wake"):
		return toy and health < 1.0
	return health >= 1.0 and ceilf(health) < most


## Takes one out of the bag. Returns the health it brings somebody to.
func use_up(n: String, health: float, most: float) -> float:
	consumables[n] -= 1
	if CONSUMABLES[n].has("wake"):
		return ceilf(most * CONSUMABLES[n].wake)
	return minf(health + ceilf(most * CONSUMABLES[n].mend), most)


## Shakes a Snow Globe in the faces of these.
func shake(n: String, them: Array) -> void:
	consumables[n] -= 1
	for f in them:
		f.snow = CONSUMABLES[n].storm


## Empties a treasure chest into the bag. Returns the thing there is no room for, if any: then it stays shut.
func open_chest(chest: Dictionary) -> String:
	for n: String in chest.holds:
		if consumables.get(n, 0) + chest.holds.count(n) > HOLD:
			return n
	for n: String in chest.holds:
		consumables[n] = consumables.get(n, 0) + 1
	gold += int(chest.gold)
	chests.append(chest.id)
	save_game()
	changed.emit()
	return ""


## What is in the great clock's chest: 65% something common, 25% something to use up, 10% a blueprint found nowhere else
## (one you have never had, while there is one). Returns {gold: n}, {scrap: {material: n}}, {item: name} or {sheet: species}.
const PRIZE_RARE := 0.10
const PRIZE_UNCOMMON := 0.25
const PRIZE_GOLD := 5
const PRIZE_SCRAP := 3
const PRIZE_SHEETS: Array[String] = ["cog_soldier", "watch_fairy"]

func draw_prize() -> Dictionary:
	var luck := randf()
	if luck < PRIZE_RARE:
		var fresh := PRIZE_SHEETS.filter(func(s): return not sheets.get(s) and not toys.any(func(t): return t.species == s))
		return {"sheet": (fresh if fresh else PRIZE_SHEETS).pick_random()}
	if luck < PRIZE_RARE + PRIZE_UNCOMMON:
		var fits := battle_goods().filter(func(n): return consumables.get(n, 0) < HOLD)
		if fits:                              # no room for either: something common instead
			return {"item": fits.pick_random()}
	if randf() < 0.5:
		return {"gold": PRIZE_GOLD}
	var some := {}
	for i in PRIZE_SCRAP:
		var m: String = MATERIALS.keys().pick_random()
		some[m] = some.get(m, 0) + 1
	return {"scrap": some}


## Opens the great clock's chest and puts what was in it into the bag.
func open_prize(chest: Dictionary) -> Dictionary:
	var got := draw_prize()
	gold += got.get("gold", 0)
	_add_scrap(got.get("scrap", {}))
	if got.has("item"):
		consumables[got.item] = consumables.get(got.item, 0) + 1
	if got.has("sheet"):
		got.level = sheet_most()          # nobody dropped it, so it suits you
		add_sheet(got.sheet, got.level)
	chests.append(chest.id)
	save_game()
	changed.emit()
	return got


## The great clock can be wound up once a day, when its chest is empty.
func can_wind(chest: Dictionary) -> bool:
	return chest.has("wind") and chest.id in chests and wound_day != today()


func wind_clock(chest: Dictionary) -> void:
	wound_day = today()
	chests.erase(chest.id)
	save_game()


## Today as a number, by the player's own clock and calendar.
func today() -> int:
	return int(Time.get_unix_time_from_datetime_dict(Time.get_date_dict_from_system())) / 86400


func gain_upgrade(n: String) -> void:
	if not n in upgrades:
		upgrades.append(n)
	if n == "Roller Skates":             # (they come out of it)
		parcel = false
	save_game()
	changed.emit()


## How many times as fast the nutcrackers walk and run, with their upgrades.
func pace() -> float:
	return upgrades.reduce(func(k: float, n: String) -> float: return k * UPGRADES[n].get("pace", 1.0), 1.0)


func xp_needed(lv: int) -> int:
	return 15 * lv


func damage(atk: float, def: float) -> int:
	return maxi(1, roundi(1.6 * atk * atk / (atk + def) * randf_range(0.85, 1.15)))


## Chance to dodge: 3% for everybody, and 1% more per point of Luck it is ahead.
func dodge_chance(attacker: Dictionary, target: Dictionary) -> float:
	return clampf(0.03 + maxf(target.luck - attacker.luck, 0.0) * 0.01, 0.0, 0.3) + target.get("dodge", 0.0)


## Chance of a big hit (half as much damage again): 1% per point of Luck.
func big_hit_chance(attacker: Dictionary) -> float:
	return clampf(attacker.luck * 0.01, 0.0, 0.4) + attacker.get("big", 0.0)


## Chance to get away: 75%, and 2% more or less per point of Speed the fastest of yours is ahead of or behind the fastest of theirs. Better with each try.
func run_chance(yours: Array, theirs: Array, tries: int) -> float:
	var top := func(side: Array) -> float: return side.map(func(f): return f.stats.spd).max()
	return clampf(0.75 + (top.call(yours) - top.call(theirs)) * 0.02, 0.4, 1.0) + tries * 0.2


func type_name(species: String) -> String:
	return MATERIALS.get(SPECIES[species].type, OWNER).name


## Does this one's type beat that one's?
func beats(a: String, b: String) -> bool:
	return BEATS.get(SPECIES[a].type, "") == SPECIES[b].type


## How many other toys of its own type stand beside this one in your party.
func mates(t: Dictionary) -> int:
	var kin := party_toys().filter(func(o): return SPECIES[o.species].type == SPECIES[t.species].type)
	return kin.size() - 1 if kin.any(func(o): return is_same(o, t)) else 0


## How much of one stat a toy gains from the others of its type. Its Charm and yours make that stronger: 1% per point, 30% at most.
func team_boost(t: Dictionary) -> float:
	var charm: float = own_stats(t).charm + my_stats().charm
	return TEAM[SPECIES[t.species].type].more * mates(t) * (1.0 + minf(charm * 0.01, 0.3) + perk(t, "team"))


## A toy's stats, with the boost from the others of its type in your party.
func toy_stats(t: Dictionary) -> Dictionary:
	var s := own_stats(t)
	var n := mates(t)
	if n > 0:
		var b: Dictionary = TEAM[SPECIES[t.species].type]
		s[b.up] *= 1.0 + team_boost(t)
		s[b.down] *= 1.0 - b.less * n
		s.hp = roundi(s.hp)
	s.big = perk(t, "big")
	s.dodge = perk(t, "dodge")
	return s


## "Tin team of 2:  Speed +15%, Luck -5%", or nothing when all toys in the party differ.
func team_text() -> String:
	for t in party_toys():
		var n := mates(t)
		if n > 0:
			var b: Dictionary = TEAM[SPECIES[t.species].type]
			return "%s team of %d:  %s +%d%%, %s -%d%%" % [type_name(t.species), n + 1, STAT_NAMES[b.up], roundi(team_boost(t) * 100), STAT_NAMES[b.down], roundi(b.less * n * 100)]
	return ""


func moves_of(species: String) -> Array:
	return COMMON + [SPECIES[species].special]


## What a fighter carries through one battle, on top of its stats and hp.
func battle_state() -> Dictionary:
	return {"rest": {}, "charged": false, "guard": false, "dizzy": 0.0, "down": 0, "late": 0, "open": 0, "snow": 0, "burn": 0, "rouse": 0, "rattle": 0, "went": false, "aimed": false}      # down = rounds until it is back in one piece; late, open = slowed: rounds left in which its next attack is easy to dodge, and the next hit on it likely a big one; went, aimed = see plan_round


func ready_in(f: Dictionary, id: String) -> int:
	return f.rest.get(id, 0)


## Marks a move as used. One extra round, because this round's end already counts one off.
func spend(f: Dictionary, id: String) -> void:
	if MOVES[id].has("rest"):
		f.rest[id] = MOVES[id].rest + 1 - f.get("quick", 0)


## True if a goes before b: moves marked "first", then Speed (yours wins ties).
func goes_first(a: Dictionary, a_move: String, b: Dictionary, b_move: String) -> bool:
	var qa: bool = MOVES[a_move].get("first", false)
	var qb: bool = MOVES[b_move].get("first", false)
	return qa if qa != qb else a.stats.spd >= b.stats.spd


## One hit of a damaging move: {dmg, big, strong}. dmg 0 = dodged, or missed because the attacker was dizzy or couldn't see for snow.
func roll_hit(who: Dictionary, at: Dictionary, id: String, can_dodge := true) -> Dictionary:
	var m: Dictionary = MOVES[id]
	if randf() < maxf(who.dizzy, BLIZZARD if who.snow > 0 else 0.0):
		return {"dmg": 0, "big": false, "missed": true}
	if can_dodge and not m.get("sure", false) and randf() < dodge_chance(who.stats, at.stats) + (SLOW if who.late > 0 else 0.0):
		return {"dmg": 0, "big": false}
	var big := randf() < big_hit_chance(who.stats) + (SLOW if at.open > 0 else 0.0)
	var atk: float = who.stats.atk + who.stats.def * m.get("def_too", 0.0)
	var dmg: float = damage(atk, at.stats.def * (1.0 - m.get("pierce", 0.0))) * (m.power + m.get("hurt", 0.0) * (1.0 - who.hp / who.stats.hp))
	var strong := beats(who.species, at.species)
	for x in [[big, 1.5], [strong, STRONG], [who.charged, CHARGED], [who.rouse > 0, ROUSED], [who.rattle > 0, RATTLED], [at.guard, GUARD]]:
		if x[0]:
			dmg *= x[1]
	return {"dmg": maxi(1, roundi(dmg)), "big": big, "strong": strong}


## Slowed until the end of the next round, or until it is used up.
func slow(f: Dictionary) -> void:
	f.late = 2
	f.open = 2


func brace(f: Dictionary) -> void:
	f.guard = true
	f.charged = true


## What someone smoldering loses at the end of this round.
func smolder(f: Dictionary) -> int:
	return maxi(1, roundi(f.stats.hp * SMOLDER))


## Counts everything down at the end of a round.
func end_round(f: Dictionary) -> void:
	f.guard = false
	for id in f.rest:
		f.rest[id] = maxi(0, f.rest[id] - 1)
	for k in ["down", "late", "open", "snow", "burn", "rouse", "rattle"]:
		f[k] = maxi(0, f[k] - 1)


## How the other side picks: half the time its special if ready, otherwise mostly a plain hit.
func pick_move(f: Dictionary, side: Array = []) -> String:
	if f.down > 0:
		return "rebuild"
	var special: String = SPECIES[f.species].special
	var idle: bool = MOVES[special].has("mend") and side and most_hurt(side).hp > HURT * most_hurt(side).stats.hp      # nobody needs it yet
	if MOVES[special].has("rouse") and side.filter(func(s): return s.hp > 0.0).size() == 1:
		idle = true                          # nobody left to rouse
	if ready_in(f, special) == 0 and not idle and randf() < 0.5:
		return special
	return "brace" if randf() < 0.15 and not f.charged else "bonk"


## Who on a side has the smallest share of its health left.
func most_hurt(side: Array) -> Dictionary:
	return side.filter(func(f): return f.hp > 0.0).reduce(func(a, b): return b if b.hp / b.stats.hp < a.hp / a.stats.hp else a)


## One of a side is mended by a move, and protected for the rest of the round. Returns how much health that gives back.
func nurse(f: Dictionary, id: String) -> float:
	f.guard = true
	return minf(ceilf(f.stats.hp * MOVES[id].mend), f.stats.hp - f.hp)


## A crow: everyone standing on its side hits harder from now on, and everyone on the other side less hard.
func rouse(side: Array, others: Array, id: String) -> void:
	for f in side:
		if f.hp > 0.0:
			f.rouse = MOVES[id].rouse
	for f in others:
		if f.hp > 0.0:
			f.rattle = MOVES[id].rattle


## What the other side will do this round: {who, move, at}. Settled before you choose, so you can see it coming.
## Any of theirs in one piece may step up and go for any of yours. They like to take turns and to spread their hits; toy owners
## look harder for a good target (a type they beat, or someone nearly worn out) than wild toys do.
func plan_round(theirs: Array, yours: Array) -> Dictionary:
	var up := theirs.filter(func(f): return f.hp > 0.0)
	var fit := up.filter(func(f): return f.down == 0)
	var who: Dictionary = _likely(fit, _eagerness) if fit else up[0]      # all in pieces: the round goes into the rebuilding
	var focus := 2.0 if theirs.any(func(f): return SPECIES[f.species].type == "owner") else 1.0
	var at: Dictionary = _likely(yours.filter(func(f): return f.hp > 0.0 and f.down == 0), func(f): return pow(_appeal(who, f), focus))
	for f in theirs:
		f.went = is_same(f, who)
	var move := pick_move(who, theirs)
	var helps: bool = MOVES[move].has("mend")
	for f in yours:
		f.aimed = is_same(f, at) and not helps
	return {"who": who, "move": move, "at": who if MOVES[move].has("rouse") else most_hurt(theirs) if helps else at}


## How much one of theirs wants to step up.
func _eagerness(f: Dictionary) -> float:
	return (0.5 if f.went else 1.0) * (2.0 if f.charged else 1.0) * (0.5 if f.dizzy > 0.0 else 1.0)


## How good a target one of yours is for this one of theirs.
func _appeal(who: Dictionary, at: Dictionary) -> float:
	var type := 1.5 if beats(who.species, at.species) else 0.7 if beats(at.species, who.species) else 1.0
	return type * (1.5 - 0.5 * at.hp / at.stats.hp) * (0.5 if at.aimed else 1.0)


## Picks one at random; the higher its weight, the likelier.
func _likely(pool: Array, weight: Callable) -> Dictionary:
	var weights := pool.map(weight)
	var left: float = randf() * weights.reduce(func(sum, w): return sum + w, 0.0)
	for i in pool.size():
		left -= weights[i]
		if left < 0.0:
			return pool[i]
	return pool[-1]


## While you look for a yeti for Dill's farm (village/farm.gd), and have no blueprint of one, they leave theirs more often.
func sheet_chance(species: String) -> float:
	var f: Dictionary = Map.data.farm
	var looking: bool = int(f.ids.went) in heard and not int(f.ids.given) in heard
	return f.chance if looking and species == f.species and sheets_of(species) == 0 else SHEET_CHANCE


## What beaten wild toys leave behind, added to what you have. levels = theirs. Returns {scrap: {material: n}, sheets: [[species, level]]}.
## A blueprint is one level below the toy that left it.
func take_loot(species: Array, levels: Array) -> Dictionary:
	var got := {"scrap": {}, "sheets": []}
	for n in species.size():
		var s: String = species[n]
		var kinds: Array = SPECIES[s].cost.keys()
		for i in kinds.size():
			if i == 0 or randf() < SECOND_SCRAP:
				got.scrap[kinds[i]] = got.scrap.get(kinds[i], 0) + 1
		if not s in beaten or randf() < sheet_chance(s):
			got.sheets.append([s, maxi(1, int(levels[n]) - 1)])
			add_sheet(s, got.sheets[-1][1])
		if not s in beaten:
			beaten.append(s)
	_add_scrap(got.scrap)
	return got


func _add_scrap(what: Dictionary, times := 1) -> void:
	for m in what:
		scrap[m] = scrap.get(m, 0) + what[m] * times


## "2 Wood, 1 Tin"
func scrap_text(what: Dictionary) -> String:
	return ", ".join(what.keys().map(func(m): return "%d %s" % [what[m], MATERIALS[m].name]))


## What an opponent pays when beaten: more for its level and for every toy it brought. Wild toys pay nothing.
func gold_for(species: String, lv: int, brought: int) -> int:
	return SPECIES[species].gold + 2 * lv + 2 * brought if SPECIES[species].has("gold") else 0


## Takes the gold. Returns false if you haven't got enough.
func pay(amount: int) -> bool:
	if gold < amount:
		return false
	gold -= amount
	return true


## Pays for orb number i of the stall's stock. The caller hands out the XP (which also saves).
func buy_orb(i: int) -> bool:
	if i in orbs_taken or not pay(ORB_PRICE):
		return false
	orbs_taken.append(i)
	return true


func can_build(species: String) -> bool:
	var cost: Dictionary = SPECIES[species].cost
	return sheets_of(species) > 0 and cost.keys().all(func(m): return scrap.get(m, 0) >= cost[m])


## Uses up the best sheet and the scrap; the new toy has the level of its blueprint.
func build(species: String) -> bool:
	if not can_build(species):
		return false
	_add_scrap(SPECIES[species].cost, -1)
	add_toy(species, sheets[species].pop_front())      # this also saves
	return true


func trade(from: String, to: String) -> bool:
	if from == to or scrap.get(from, 0) < TRADE:
		return false
	_add_scrap({from: -TRADE, to: 1})
	save_game()
	changed.emit()
	return true


func sheets_of(species: String) -> int:
	return sheets.get(species, []).size()


func add_sheet(species: String, lv: int) -> void:
	sheets[species] = sheets.get(species, []) + [lv]
	sheets[species].sort()
	sheets[species].reverse()


## How far you can raise a blueprint yourself: to one level below your own.
func sheet_most() -> int:
	return maxi(1, level - 1)


## What one more level costs: scrap of the toy's main material, more for high levels.
func raise_cost(species: String) -> int:
	return 2 + int(sheets[species][0]) / 10


func can_raise(species: String) -> bool:
	return sheets_of(species) > 0 and sheets[species][0] < sheet_most() and scrap.get(SPECIES[species].cost.keys()[0], 0) >= raise_cost(species)


## Raises the best of its blueprints by one level.
func raise_sheet(species: String) -> bool:
	if not can_raise(species):
		return false
	_add_scrap({SPECIES[species].cost.keys()[0]: -raise_cost(species)})
	sheets[species][0] += 1
	save_game()
	changed.emit()
	return true


## A sheet is spare when you hold two, or already own that toy.
func spare_sheet(species: String) -> bool:
	var n := sheets_of(species)
	return n > 1 or (n == 1 and toys.any(func(t): return t.species == species))


## The worst of its sheets, if spare, becomes one scrap of the toy's main material.
func salvage_sheet(species: String) -> void:
	if spare_sheet(species):
		sheets[species].pop_back()
		_add_scrap({SPECIES[species].cost.keys()[0]: 1})
		save_game()
		changed.emit()


## What taking a toy apart gives back: half of each material, rounded up.
func parts_of(species: String) -> Dictionary:
	var out := {}
	for m in SPECIES[species].cost:
		out[m] = ceili(SPECIES[species].cost[m] / 2.0)
	return out


func take_apart(i: int) -> void:
	_add_scrap(parts_of(toys[i].species))
	part_with(i)


## A toy leaves you for good.
func part_with(i: int) -> void:
	toys.remove_at(i)
	party.assign(party.filter(func(k): return k != i).map(func(k): return k - 1 if k > i else k))
	save_game()
	changed.emit()


func party_toys() -> Array:
	return party.map(func(i): return toys[i])


## Put a toy in the party, or take it out again. Does nothing when the party is full.
func toggle_party(i: int) -> void:
	if i in party:
		party.erase(i)
	elif party.size() < PARTY_MAX:
		party.append(i)
	save_game()
	changed.emit()


## A random toy for the path: each kind has this many tickets in the draw, by its rarity.
const TICKETS := {"Common": 6, "Uncommon": 3, "Rare": 1}
const SEED_TICKETS := {"Common": 6, "Uncommon": 6, "Rare": 4}      ## the same while birdseed lies about
## Who lives on each path: Station Lane East, Station Lane South, Ridge Line Road, the dark forest, the Mountain Pass, and its last stretch, up to the rat soldiers' hideout; the road north from there, the yetis' hollow beside it, and the wood around Lantern Village.
const PATHS: Array[Array] = [["windup_rat", "train", "bear", "fairy"], ["dove", "goose", "fairy"], ["dove", "goose", "fairy"], ["windup_rat", "cannon", "swan"], ["goose", "goose", "bear", "bear", "golem"], ["goose", "bear", "yeti", "yeti"], ["goose", "goose", "bear", "bear", "golem"], ["bear", "yeti", "yeti", "yeti", "yeti"], ["windup_rat", "dove", "lantern", "yeti", "yeti", "reindeer"]]      # named twice = twice the tickets: one toy in thirteen on the pass is a Block Golem

func roll_wild(path := 0) -> String:
	var draw: Array[String] = []
	for s: String in PATHS[path]:
		var kind: String = SPECIES[s].get("rarity", "")
		for i in (SEED_TICKETS if seed_left > 0.0 else TICKETS).get(kind, 0):
			draw.append(s)
	return draw.pick_random()


func add_xp(amount: int) -> void:
	xp += amount
	while level < LEVEL_MAX and xp >= xp_needed(level):
		xp -= xp_needed(level)
		level += 1
		hp = my_stats().hp
		levelled_up.emit(level)
	if level == LEVEL_MAX:
		xp = 0
	save_game()
	changed.emit()


## Returns true if the toy went up a level.
func add_toy_xp(t: Dictionary, amount: int) -> bool:
	var up := false
	t.xp += amount
	while t.level < LEVEL_MAX and t.xp >= xp_needed(t.level):
		t.xp -= xp_needed(t.level)
		t.level += 1
		up = true
	if t.level == LEVEL_MAX:
		t.xp = 0
	return up


func add_toy(species: String, lv: int) -> void:
	var t := {"species": species, "level": lv, "xp": 0, "quirk": roll_quirk(species)}
	t.hp = float(own_stats(t).hp)
	toys.append(t)
	if party.size() < PARTY_MAX:
		party.append(toys.size() - 1)
	save_game()
	changed.emit()


func save_game() -> void:
	var own := toys.map(func(t: Dictionary) -> Dictionary: return {"species": t.species, "level": t.level, "xp": t.xp, "quirk": t.quirk, "marks": t.get("marks", []), "hp": t.hp})
	var text := JSON.stringify({"level": level, "xp": xp, "toys": own, "party": party, "bag": bag, "weapon": weapon,
			"scrap": scrap, "sheets": sheets, "beaten": beaten, "orbs_taken": orbs_taken, "gold": gold, "heard": heard, "keepsakes": keepsakes, "worn": worn, "upgrades": upgrades, "parcel": parcel, "consumables": consumables, "chests": chests, "wound_day": wound_day, "bundle_day": bundle_day, "seed": seed_left, "seed_road": seed_road, "spray": spray_left, "errand": errand, "pass_rat": pass_rat, "mail": mail, "mail_day": mail_day, "follow": follow, "orders": orders, "soldiers": soldiers, "pals": pals, "haven": haven, "where": where})
	if text == _written:
		return
	var f := FileAccess.open(save_path(file), FileAccess.WRITE)
	if f:
		f.store_string(text)
		_written = text


func load_game() -> void:
	var rolled := false                   # toys from before there were quirks get theirs now, once
	where = []
	haven = ""
	_written = ""
	level = 1; xp = 0; bag = []; weapon = ""; gold = 0; worn = ""; orders = 0
	keepsakes.clear()
	upgrades.clear()
	parcel = false
	consumables.clear()
	chests.clear()
	mail = ""
	mail_day = 0
	follow = ""
	wound_day = 0
	bundle_day = 0
	seed_left = 0.0
	seed_road = -1
	spray_left = 0.0
	errand = 0
	pass_rat = 0
	heard.clear()
	party.clear()
	toys.clear()
	beaten.clear()
	soldiers.clear()
	pals.clear()
	orbs_taken.clear()
	sheets = {}
	scrap = {}
	for m in MATERIALS:
		scrap[m] = 0
	if FileAccess.file_exists(save_path(file)):
		var d = JSON.parse_string(FileAccess.get_file_as_string(save_path(file)))
		if d is Dictionary:
			level = clampi(int(d.get("level", 1)), 1, LEVEL_MAX)
			xp = int(d.get("xp", 0))
			gold = maxi(0, int(d.get("gold", 0)))
			orders = clampi(int(d.get("orders", 0)), 0, 3)
			for n in 3:
				if orders >= 2 and float(n) in d.get("soldiers", []):
					soldiers.append(n)
			for s in d.get("pals", []):
				if SPECIES.has(s) and not s in pals:
					pals.append(s)
			for k: String in KEEPSAKES:
				if k in d.get("keepsakes", []):
					keepsakes.append(k)
			for k: String in UPGRADES:
				if k in d.get("upgrades", []):
					upgrades.append(k)
			parcel = d.get("parcel", false) == true and 2 in soldiers
			for k: String in CONSUMABLES:
				consumables[k] = clampi(int(d.get("consumables", {}).get(k, 0)), 0, HOLD)
			for k in d.get("chests", []):
				if k is String and not k in chests:
					chests.append(k)
			mail = str(d.get("mail", ""))
			haven = str(d.get("haven", ""))
			follow = str(d.get("follow", ""))
			mail_day = int(d.get("mail_day", 0))
			wound_day = int(d.get("wound_day", 0))
			bundle_day = int(d.get("bundle_day", 0))
			seed_left = clampf(float(d.get("seed", 0.0)), 0.0, 5400.0)
			seed_road = clampi(int(d.get("seed_road", -1)), -1, PATHS.size() - 1)
			spray_left = clampf(float(d.get("spray", 0.0)), 0.0, 5400.0)
			errand = int(d.get("errand", 0))
			pass_rat = clampi(int(d.get("pass_rat", maxi(0, errand - 1))), 0, 2)      # (older saves: he was not there yet)
			worn = d.get("worn", "") if d.get("worn", "") in keepsakes else ""
			for i in d.get("heard", range(mini(3, int(d.get("tips", 0))))):      # older saves only counted them
				if not int(i) in heard:
					heard.append(int(i))
			for t in d.get("toys", []):
				if SPECIES.has(t.species):
					var lv := clampi(int(t.level), 1, LEVEL_MAX)
					if t.get("quirk") is Array and t.quirk.size() == 5:
						t.quirk.append(0)     # from before there was Charm
					var known := good_quirk(t.get("quirk"))
					rolled = rolled or not known
					var own := {"species": t.species, "level": lv, "xp": int(t.xp), "quirk": t.quirk.map(func(n): return int(n)) if known else roll_quirk(t.species)}
					own.marks = []
					for m in (t.marks if t.get("marks") is Array else []):
						if milestone_due(own):
							own.marks.append(clampi(int(m), 0, 1))
					own.hp = maxf(0.0, float(t.get("hp", INF)))      # (older saves: in perfect shape)
					toys.append(own)
			for i in d.get("party", [d.get("partner", -1)]):      # older saves had a single partner
				if int(i) >= 0 and int(i) < toys.size() and party.size() < PARTY_MAX and not int(i) in party:
					party.append(int(i))
			for t in toys:
				t.hp = minf(t.hp, toy_stats(t).hp)
				t.full = float(toy_stats(t).hp)
			if d.get("where") is Array:
				where = d.where
			elif d.get("where") is Dictionary and d.where.has("at"):      # for a day it held all three
				where = [d.where.active] + d.where.at[int(d.where.active)]
			weapon = str(d.get("weapon", ""))
			for i in d.get("bag", []):
				if i is Dictionary:           # each nutcracker used to hold his own: keep the one you had in hand, or else any
					if i.holder and (weapon == "" or (where and i.holder == ["Player", "RedPlayer", "BluePlayer"][int(where[0])])):
						weapon = i.name
					bag.append(i.name)
				else:
					bag.append(str(i))
			if not weapon in bag:
				weapon = ""
			for i in d.get("orbs_taken", []):
				orbs_taken.append(int(i))
			for m in d.get("scrap", {}):
				var now: String = "glass" if m == "plastic" else m      # glass took the place of plastic
				if MATERIALS.has(now):
					scrap[now] += maxi(0, int(d.scrap[m]))
			for s in d.get("sheets", {}):
				if SPECIES.has(s) and SPECIES[s].has("cost"):
					if d.sheets[s] is Array:
						for lv in d.sheets[s]:
							add_sheet(s, clampi(int(lv), 1, LEVEL_MAX))
					else:                 # from before they had levels: only how many
						for i in int(d.sheets[s]):
							add_sheet(s, OLD_SHEET)
			for s in d.get("beaten", []):
				if SPECIES.has(s):
					beaten.append(s)
			for i in range(toys.size() - 1, -1, -1):      # rat soldiers could be built for a short while: give their scrap back
				if not SPECIES[toys[i].species].has("cost"):
					toys.remove_at(i)
					party.assign(party.filter(func(k): return k != i).map(func(k): return k - 1 if k > i else k))
					_add_scrap({"wood": 4, "tin": 2})
	hp = my_stats().hp
	if rolled:
		save_game()


## A new game in this save file (or the one being played). Whatever was in it is deleted.
func start_over(n := -1) -> void:
	file = n if n >= 0 else file
	if FileAccess.file_exists(save_path(file)):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path(file)))
	load_game()
	save_game()
	get_tree().reload_current_scene()


func open_file(n: int) -> void:
	file = n
	load_game()
	get_tree().reload_current_scene()
