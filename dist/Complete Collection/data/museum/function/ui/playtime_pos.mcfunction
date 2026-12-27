execute if score #ix museum.tmp >= #ln museum.tmp run return 0
execute store result storage museum:tmp px.i int 1 run scoreboard players get #ix museum.tmp
function museum:ui/playtime_cmp with storage museum:tmp px
execute if score #ot museum.tmp < #tt museum.tmp run return 0
scoreboard players add #ix museum.tmp 1
function museum:ui/playtime_pos
