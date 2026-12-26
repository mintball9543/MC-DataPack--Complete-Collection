scoreboard players set #new museum.tmp 0
execute store result storage museum:tmp j.p int 1 run scoreboard players get @s museum.pid
data modify storage museum:tmp ew set value []
function museum:join/got_list with storage museum:tmp j
scoreboard players set #lo museum.tmp 0
scoreboard players set #cnt museum.tmp 0
data modify storage museum:tmp hv set value [{"text":""},{"text":"공유받은 발전과제","color":"yellow","bold":true}]
function museum:join/collect
execute if score #cnt museum.tmp matches 0 run data modify storage museum:tmp hv append value {"text":"\n없음","color":"gray"}
scoreboard players operation #more museum.tmp = #cnt museum.tmp
scoreboard players remove #more museum.tmp 20
execute store result storage museum:tmp hm.n int 1 run scoreboard players get #more museum.tmp
execute if score #more museum.tmp matches 1.. run function museum:join/hover_more with storage museum:tmp hm
execute store result storage museum:tmp j.da int 1 run scoreboard players get #cnt museum.tmp
scoreboard players operation #new museum.tmp += #cnt museum.tmp
data modify storage museum:tmp j.ha set from storage museum:tmp hv
data modify storage museum:tmp ew set value []
data modify storage museum:tmp ew set from storage museum:log ev.i
scoreboard players operation #lo museum.tmp = @s museum.li
scoreboard players set #cnt museum.tmp 0
data modify storage museum:tmp hv set value [{"text":""},{"text":"새로 전시한 아이템","color":"aqua","bold":true}]
function museum:join/collect
execute if score #cnt museum.tmp matches 0 run data modify storage museum:tmp hv append value {"text":"\n없음","color":"gray"}
scoreboard players operation #more museum.tmp = #cnt museum.tmp
scoreboard players remove #more museum.tmp 20
execute store result storage museum:tmp hm.n int 1 run scoreboard players get #more museum.tmp
execute if score #more museum.tmp matches 1.. run function museum:join/hover_more with storage museum:tmp hm
execute store result storage museum:tmp j.di int 1 run scoreboard players get #cnt museum.tmp
scoreboard players operation #new museum.tmp += #cnt museum.tmp
data modify storage museum:tmp j.hi set from storage museum:tmp hv
data modify storage museum:tmp ew set value []
data modify storage museum:tmp ew set from storage museum:log ev.m
scoreboard players operation #lo museum.tmp = @s museum.lm
scoreboard players set #cnt museum.tmp 0
data modify storage museum:tmp hv set value [{"text":""},{"text":"새로 전시한 몹","color":"green","bold":true}]
function museum:join/collect
execute if score #cnt museum.tmp matches 0 run data modify storage museum:tmp hv append value {"text":"\n없음","color":"gray"}
scoreboard players operation #more museum.tmp = #cnt museum.tmp
scoreboard players remove #more museum.tmp 20
execute store result storage museum:tmp hm.n int 1 run scoreboard players get #more museum.tmp
execute if score #more museum.tmp matches 1.. run function museum:join/hover_more with storage museum:tmp hm
execute store result storage museum:tmp j.dm int 1 run scoreboard players get #cnt museum.tmp
scoreboard players operation #new museum.tmp += #cnt museum.tmp
data modify storage museum:tmp j.hm set from storage museum:tmp hv
execute if score #new museum.tmp matches 0 run return run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"지난 접속 이후 새로 달성된 것은 없어요.","color":"gray"}]
function museum:join/diff_msg with storage museum:tmp j
