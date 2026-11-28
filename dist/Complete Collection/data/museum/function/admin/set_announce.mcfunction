$scoreboard players set #announce museum.cfg $(v)
execute if score #announce museum.cfg matches 1 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"새 전시 알림 켜짐","color":"green"}]
execute if score #announce museum.cfg matches 0 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"새 전시 알림 꺼짐","color":"yellow"}]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
