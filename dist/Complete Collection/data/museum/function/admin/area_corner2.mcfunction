execute unless entity @e[type=minecraft:marker,tag=museum.p1] run return run function museum:admin/area_corner_err
execute align xyz summon minecraft:marker run tag @s add museum.p2
execute store result score #x1 museum.tmp run data get entity @e[type=minecraft:marker,tag=museum.p1,limit=1] Pos[0]
execute store result score #y1 museum.tmp run data get entity @e[type=minecraft:marker,tag=museum.p1,limit=1] Pos[1]
execute store result score #z1 museum.tmp run data get entity @e[type=minecraft:marker,tag=museum.p1,limit=1] Pos[2]
execute store result score #x2 museum.tmp run data get entity @e[type=minecraft:marker,tag=museum.p2,limit=1] Pos[0]
execute store result score #y2 museum.tmp run data get entity @e[type=minecraft:marker,tag=museum.p2,limit=1] Pos[1]
execute store result score #z2 museum.tmp run data get entity @e[type=minecraft:marker,tag=museum.p2,limit=1] Pos[2]
kill @e[type=minecraft:marker,tag=museum.p1]
kill @e[type=minecraft:marker,tag=museum.p2]
scoreboard players operation #mx museum.tmp = #x1 museum.tmp
scoreboard players operation #mx museum.tmp < #x2 museum.tmp
scoreboard players operation #dx museum.tmp = #x1 museum.tmp
scoreboard players operation #dx museum.tmp -= #x2 museum.tmp
execute if score #dx museum.tmp matches ..-1 run scoreboard players operation #dx museum.tmp *= #cm1 museum.stat
execute store result storage museum:tmp ad.x int 1 run scoreboard players get #mx museum.tmp
scoreboard players operation #my museum.tmp = #y1 museum.tmp
scoreboard players operation #my museum.tmp < #y2 museum.tmp
scoreboard players operation #dy museum.tmp = #y1 museum.tmp
scoreboard players operation #dy museum.tmp -= #y2 museum.tmp
execute if score #dy museum.tmp matches ..-1 run scoreboard players operation #dy museum.tmp *= #cm1 museum.stat
execute store result storage museum:tmp ad.y int 1 run scoreboard players get #my museum.tmp
scoreboard players operation #mz museum.tmp = #z1 museum.tmp
scoreboard players operation #mz museum.tmp < #z2 museum.tmp
scoreboard players operation #dz museum.tmp = #z1 museum.tmp
scoreboard players operation #dz museum.tmp -= #z2 museum.tmp
execute if score #dz museum.tmp matches ..-1 run scoreboard players operation #dz museum.tmp *= #cm1 museum.stat
execute store result storage museum:tmp ad.z int 1 run scoreboard players get #mz museum.tmp
tag @s add museum.caller
function museum:admin/area_corner_make with storage museum:tmp ad
tag @s remove museum.caller
execute if entity @s[type=minecraft:player] run function museum:ui/settings
