tag @s add museum.box
execute store result storage museum:tmp mg.r int 1 run scoreboard players get @s museum.r
scoreboard players operation @s museum.dx = @s museum.r
scoreboard players operation @s museum.dx *= #c2 museum.stat
scoreboard players operation @s museum.dy = @s museum.dx
scoreboard players operation @s museum.dz = @s museum.dx
function museum:admin/area_migrate2 with storage museum:tmp mg
