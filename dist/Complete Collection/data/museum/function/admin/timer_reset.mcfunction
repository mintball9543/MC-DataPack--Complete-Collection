stopwatch restart museum:play
tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"도전 타이머를 처음부터 다시 시작했습니다.","color":"yellow"}]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
