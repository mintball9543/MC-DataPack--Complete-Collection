execute if score #i museum.tmp >= #end museum.tmp run return 0
execute store result storage museum:tmp a.i int 1 run scoreboard players get #i museum.tmp
function museum:ui/page_take with storage museum:tmp a
scoreboard players add #i museum.tmp 1
function museum:ui/page_loop
