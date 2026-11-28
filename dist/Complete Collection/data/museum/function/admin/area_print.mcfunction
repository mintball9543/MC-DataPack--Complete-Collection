execute store result storage museum:tmp ap.x int 1 run data get entity @s Pos[0]
execute store result storage museum:tmp ap.y int 1 run data get entity @s Pos[1]
execute store result storage museum:tmp ap.z int 1 run data get entity @s Pos[2]
scoreboard players operation #sx museum.tmp = @s museum.dx
scoreboard players add #sx museum.tmp 1
execute store result storage museum:tmp ap.sx int 1 run scoreboard players get #sx museum.tmp
scoreboard players operation #sy museum.tmp = @s museum.dy
scoreboard players add #sy museum.tmp 1
execute store result storage museum:tmp ap.sy int 1 run scoreboard players get #sy museum.tmp
scoreboard players operation #sz museum.tmp = @s museum.dz
scoreboard players add #sz museum.tmp 1
execute store result storage museum:tmp ap.sz int 1 run scoreboard players get #sz museum.tmp
function museum:admin/area_print_msg with storage museum:tmp ap
