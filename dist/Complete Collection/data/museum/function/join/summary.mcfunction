tag @s remove museum.joined
function museum:gen/adv_count
data modify storage museum:tmp j set value {}
execute store result storage museum:tmp j.a int 1 run scoreboard players get @s museum.adv
execute store result storage museum:tmp j.at int 1 run scoreboard players get #adv_total museum.stat
scoreboard players operation #j museum.tmp = @s museum.adv
scoreboard players operation #j museum.tmp *= #c100 museum.stat
execute if score #adv_total museum.stat matches 1.. run scoreboard players operation #j museum.tmp /= #adv_total museum.stat
execute store result storage museum:tmp j.ap int 1 run scoreboard players get #j museum.tmp
execute store result storage museum:tmp j.i int 1 run scoreboard players get #items museum.stat
execute store result storage museum:tmp j.it int 1 run scoreboard players get #items_total museum.stat
scoreboard players operation #j museum.tmp = #items museum.stat
scoreboard players operation #j museum.tmp *= #c100 museum.stat
execute if score #items_total museum.stat matches 1.. run scoreboard players operation #j museum.tmp /= #items_total museum.stat
execute store result storage museum:tmp j.ip int 1 run scoreboard players get #j museum.tmp
execute store result storage museum:tmp j.m int 1 run scoreboard players get #mobs museum.stat
execute store result storage museum:tmp j.mt int 1 run scoreboard players get #mobs_total museum.stat
scoreboard players operation #j museum.tmp = #mobs museum.stat
scoreboard players operation #j museum.tmp *= #c100 museum.stat
execute if score #mobs_total museum.stat matches 1.. run scoreboard players operation #j museum.tmp /= #mobs_total museum.stat
execute store result storage museum:tmp j.mp int 1 run scoreboard players get #j museum.tmp
execute if entity @s[tag=museum.known] if score @s museum.li matches 0.. run function museum:join/diff
tag @s add museum.known
function museum:join/progress with storage museum:tmp j
