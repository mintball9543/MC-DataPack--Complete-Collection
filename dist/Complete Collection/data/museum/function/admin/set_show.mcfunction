$scoreboard players set #show_areas museum.cfg $(v)
execute if score #show_areas museum.cfg matches 1 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"구역 테두리 표시 켜짐 — 끌 때까지 계속 보입니다.","color":"green"}]
execute if score #show_areas museum.cfg matches 0 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"구역 테두리 표시 꺼짐","color":"yellow"}]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
