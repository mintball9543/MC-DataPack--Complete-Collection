kill @e[type=minecraft:marker,tag=museum.p1]
execute align xyz summon minecraft:marker run tag @s add museum.p1
tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"꼭짓점 1을 발밑 블록으로 지정했습니다(초록 반짝임). 대각선 반대쪽 끝으로 가서 ‘꼭짓점 2’를 누르세요.","color":"green"}]
tellraw @s {"text":"  → 꼭짓점 2 지정하기 (클릭)","color":"aqua","underlined":true,"click_event":{"action":"run_command","command":"/function museum:admin/area_corner2"}}
execute if entity @s[type=minecraft:player] run dialog clear @s
