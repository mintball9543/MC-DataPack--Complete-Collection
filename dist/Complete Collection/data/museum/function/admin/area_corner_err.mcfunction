tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"먼저 ‘꼭짓점 1 지정’을 눌러 한쪽 끝을 정하세요.","color":"red"}]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
