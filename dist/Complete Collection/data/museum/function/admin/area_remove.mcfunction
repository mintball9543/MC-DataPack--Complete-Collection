tag @e[type=minecraft:marker] remove museum.del
tag @s add museum.caller
execute as @e[type=minecraft:marker,tag=museum.box] at @s run function museum:admin/area_remove_chk
tag @s remove museum.caller
execute unless entity @e[type=minecraft:marker,tag=museum.del] run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"지금 서 있는 곳은 어떤 구역 안도 아닙니다. 지울 구역 안으로 들어가서 누르세요.","color":"red"}]
execute if entity @e[type=minecraft:marker,tag=museum.del] run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"지금 서 있는 전시 구역을 삭제했습니다.","color":"yellow"}]
kill @e[type=minecraft:marker,tag=museum.del]
execute if entity @s[type=minecraft:player] run function museum:ui/settings
