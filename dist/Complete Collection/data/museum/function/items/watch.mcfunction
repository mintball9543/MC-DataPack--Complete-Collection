execute unless items entity @s contents * run return run execute if entity @s[tag=!museum.empty] run function museum:items/frame_empty
execute if entity @s[tag=museum.natural] run return 0
execute if entity @s[tag=museum.seen] at @s run return run function museum:items/frame_legacy
function museum:items/frame_filled
