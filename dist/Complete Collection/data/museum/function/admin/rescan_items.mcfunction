data modify storage museum:data found set value {}
scoreboard players set #items museum.stat 0
tag @e[type=#museum:frames] remove museum.seen
scoreboard players set #announce_bak museum.cfg 0
scoreboard players operation #announce_bak museum.cfg = #announce museum.cfg
scoreboard players set #announce museum.cfg 0
execute as @e[type=#museum:frames] if items entity @s contents * run function museum:items/frame_new
scoreboard players operation #announce museum.cfg = #announce_bak museum.cfg
tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"아이템 기록을 다시 검사했습니다: ","color":"yellow"},{"score":{"name":"#items","objective":"museum.stat"},"color":"aqua"},{"text":" / ","color":"gray"},{"score":{"name":"#items_total","objective":"museum.stat"},"color":"gray"}]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
