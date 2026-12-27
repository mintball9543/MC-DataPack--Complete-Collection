kill @e[type=minecraft:marker,tag=museum.area]
tag @e remove museum.mob_seen
schedule clear museum:slow
schedule clear museum:draw
kill @e[type=minecraft:marker,tag=museum.p1]
execute if score #pt_tab museum.cfg matches 1 run scoreboard objectives setdisplay list
scoreboard objectives remove museum.dx
scoreboard objectives remove museum.dy
scoreboard objectives remove museum.dz
scoreboard objectives remove museum.pt
scoreboard objectives remove museum.pth
scoreboard objectives remove museum.ptm
scoreboard objectives remove museum.got
scoreboard objectives remove museum.left
scoreboard objectives remove museum.li
scoreboard objectives remove museum.lm
scoreboard objectives remove museum.ses
scoreboard objectives remove museum.pid
scoreboard objectives remove museum.pb
scoreboard objectives remove museum.day
scoreboard objectives remove museum
scoreboard objectives remove museum.stat
scoreboard objectives remove museum.adv
scoreboard objectives remove museum.cfg
scoreboard objectives remove museum.tmp
scoreboard objectives remove museum.r
tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"점수판/구역을 정리했습니다. 이제 ","color":"yellow"},{"text":"/datapack disable \"file/Complete Collection.zip\"","color":"aqua"},{"text":" 를 실행하세요. (기록은 storage 에 남아 있어 다시 설치하면 복구됩니다)","color":"yellow"}]
