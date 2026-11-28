execute unless entity @e[type=minecraft:marker,tag=museum.area] run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"설정된 전시 구역이 없습니다. (멀리 있어 로딩되지 않은 구역은 안 보일 수 있어요)","color":"red"}]
execute if entity @e[type=minecraft:marker,tag=museum.area] run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"전시 구역 목록 (좌표 클릭 → 이동 명령 입력):","color":"yellow"}]
tag @s add museum.caller
execute as @e[type=minecraft:marker,tag=museum.box] run function museum:admin/area_print
tag @s remove museum.caller
execute if entity @s[type=minecraft:player] run dialog clear @s
