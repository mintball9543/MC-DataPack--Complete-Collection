$scoreboard players set #w museum.tmp $(w)
$scoreboard players set #h museum.tmp $(h)
execute unless score #w museum.tmp matches 1..1024 run return run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"가로·세로(w)는 1~1024 사이로 정하세요.","color":"red"}]
execute unless score #h museum.tmp matches 1..512 run return run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"높이(h)는 1~512 사이로 정하세요.","color":"red"}]
scoreboard players operation #dx museum.tmp = #w museum.tmp
scoreboard players remove #dx museum.tmp 1
scoreboard players operation #dz museum.tmp = #dx museum.tmp
scoreboard players operation #dy museum.tmp = #h museum.tmp
scoreboard players remove #dy museum.tmp 1
scoreboard players operation #hw museum.tmp = #w museum.tmp
scoreboard players operation #hw museum.tmp /= #c2 museum.stat
execute store result storage museum:tmp ad.hw int 1 run scoreboard players get #hw museum.tmp
tag @s add museum.caller
function museum:admin/area_add2 with storage museum:tmp ad
tag @s remove museum.caller
execute if entity @s[type=minecraft:player] run function museum:ui/settings
