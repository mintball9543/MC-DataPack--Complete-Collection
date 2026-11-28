$scoreboard players set #pt_tab museum.cfg $(v)
execute if score #pt_tab museum.cfg matches 1 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"탭(Tab) 목록 플레이타임 표시 켜짐","color":"green"}]
execute if score #pt_tab museum.cfg matches 0 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"탭(Tab) 목록 플레이타임 표시 꺼짐","color":"yellow"}]
execute if score #pt_tab museum.cfg matches 1 run scoreboard objectives setdisplay list museum.pt
execute if score #pt_tab museum.cfg matches 0 run scoreboard objectives setdisplay list
execute if entity @s[type=minecraft:player] run function museum:ui/settings
