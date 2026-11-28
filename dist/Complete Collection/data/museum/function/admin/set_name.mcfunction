$scoreboard players set #need_name museum.cfg $(v)
execute if score #need_name museum.cfg matches 1 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"몹 이름표 필수 켜짐 — 이름표를 붙인 몹만 전시로 인정합니다.","color":"green"}]
execute if score #need_name museum.cfg matches 0 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"몹 이름표 필수 꺼짐 — 구역 안의 몹은 모두 인정합니다.","color":"yellow"}]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
