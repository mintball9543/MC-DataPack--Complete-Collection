data modify storage museum:data mobs set value {}
scoreboard players set #mobs museum.stat 0
tag @e remove museum.mob_seen
scoreboard players operation #announce_bak museum.cfg = #announce museum.cfg
scoreboard players set #announce museum.cfg 0
execute as @e[type=minecraft:marker,tag=museum.box] at @s run function museum:mobs/scan_area
scoreboard players operation #announce museum.cfg = #announce_bak museum.cfg
tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"몹 기록을 다시 검사했습니다: ","color":"yellow"},{"score":{"name":"#mobs","objective":"museum.stat"},"color":"aqua"},{"text":" / ","color":"gray"},{"score":{"name":"#mobs_total","objective":"museum.stat"},"color":"gray"}]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
