scoreboard players operation #di museum.tmp = #items museum.stat
scoreboard players operation #di museum.tmp -= @s museum.li
scoreboard players operation #dm museum.tmp = #mobs museum.stat
scoreboard players operation #dm museum.tmp -= @s museum.lm
scoreboard players operation #da museum.tmp = @s museum.got
execute store result storage museum:tmp j.di int 1 run scoreboard players get #di museum.tmp
execute store result storage museum:tmp j.dm int 1 run scoreboard players get #dm museum.tmp
execute store result storage museum:tmp j.da int 1 run scoreboard players get #da museum.tmp
execute if score #di museum.tmp matches 0 if score #dm museum.tmp matches 0 if score #da museum.tmp matches 0 run return run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"지난 접속 이후 새로 달성된 것은 없어요.","color":"gray"}]
function museum:join/diff_msg with storage museum:tmp j
