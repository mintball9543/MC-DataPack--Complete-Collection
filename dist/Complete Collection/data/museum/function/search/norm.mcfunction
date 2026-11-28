execute if score #qi museum.tmp >= #ql museum.tmp run return 0
execute store result storage museum:tmp sq.i int 1 run scoreboard players get #qi museum.tmp
scoreboard players add #qi museum.tmp 1
execute store result storage museum:tmp sq.j int 1 run scoreboard players get #qi museum.tmp
function museum:search/norm_char with storage museum:tmp sq
function museum:search/norm
