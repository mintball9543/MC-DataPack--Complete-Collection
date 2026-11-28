tag @s add museum.area
tag @s add museum.box
scoreboard players operation @s museum.dx = #dx museum.tmp
scoreboard players operation @s museum.dy = #dy museum.tmp
scoreboard players operation @s museum.dz = #dz museum.tmp
scoreboard players set #show_areas museum.cfg 1
scoreboard players operation #sx museum.tmp = #dx museum.tmp
scoreboard players add #sx museum.tmp 1
execute store result storage museum:tmp ad.sx int 1 run scoreboard players get #sx museum.tmp
scoreboard players operation #sy museum.tmp = #dy museum.tmp
scoreboard players add #sy museum.tmp 1
execute store result storage museum:tmp ad.sy int 1 run scoreboard players get #sy museum.tmp
scoreboard players operation #sz museum.tmp = #dz museum.tmp
scoreboard players add #sz museum.tmp 1
execute store result storage museum:tmp ad.sz int 1 run scoreboard players get #sz museum.tmp
function museum:admin/area_init_msg with storage museum:tmp ad
