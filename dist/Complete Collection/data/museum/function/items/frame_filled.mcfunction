tag @s add museum.seen
execute if entity @s[tag=museum.placed] run return 0
execute if entity @s[tag=!museum.empty] run return run tag @s add museum.natural
function museum:items/frame_placed
