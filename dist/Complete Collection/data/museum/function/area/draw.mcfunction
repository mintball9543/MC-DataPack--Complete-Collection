scoreboard players operation #sx museum.tmp = @s museum.dx
scoreboard players add #sx museum.tmp 1
execute store result storage museum:tmp dr.sx int 1 run scoreboard players get #sx museum.tmp
scoreboard players operation #sy museum.tmp = @s museum.dy
scoreboard players add #sy museum.tmp 1
execute store result storage museum:tmp dr.sy int 1 run scoreboard players get #sy museum.tmp
scoreboard players operation #sz museum.tmp = @s museum.dz
scoreboard players add #sz museum.tmp 1
execute store result storage museum:tmp dr.sz int 1 run scoreboard players get #sz museum.tmp
function museum:area/draw_m with storage museum:tmp dr
