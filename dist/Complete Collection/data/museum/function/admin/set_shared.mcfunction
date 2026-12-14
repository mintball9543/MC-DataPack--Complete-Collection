$scoreboard players set #shared museum.cfg $(v)
execute if score #shared museum.cfg matches 1 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"발전과제 공유 모드 켜짐 — 한 명이 달성하면 모두에게 지급됩니다. (접속 중이 아닌 사람은 다음에 들어올 때)","color":"green"}]
execute if score #shared museum.cfg matches 0 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"발전과제 공유 모드 꺼짐 — 각자 따로 달성합니다. (이미 지급된 과제는 그대로 남습니다)","color":"yellow"}]
execute if score #shared museum.cfg matches 1 run function museum:adv/sync
execute if entity @s[type=minecraft:player] run function museum:ui/settings
