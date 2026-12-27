scoreboard players set #el museum.tmp 0
execute store result score #el museum.tmp run stopwatch query museum:play 1
scoreboard players operation #d museum.tmp = #el museum.tmp
scoreboard players operation #d museum.tmp /= #c86400 museum.stat
scoreboard players operation #h museum.tmp = #el museum.tmp
scoreboard players operation #h museum.tmp %= #c86400 museum.stat
scoreboard players operation #h museum.tmp /= #c3600 museum.stat
scoreboard players operation #m museum.tmp = #el museum.tmp
scoreboard players operation #m museum.tmp %= #c3600 museum.stat
scoreboard players operation #m museum.tmp /= #c60 museum.stat
execute store result storage museum:tmp rec.d int 1 run scoreboard players get #d museum.tmp
execute store result storage museum:tmp rec.h int 1 run scoreboard players get #h museum.tmp
execute store result storage museum:tmp rec.m int 1 run scoreboard players get #m museum.tmp
execute store result score #gd museum.tmp run time query gametime
scoreboard players operation #gd museum.tmp /= #c24000 museum.stat
scoreboard players add #gd museum.tmp 1
execute store result storage museum:tmp rec.gd int 1 run scoreboard players get #gd museum.tmp
function museum:log/stamp_fmt with storage museum:tmp rec
execute if data storage museum:log {pre:1b} run data modify storage museum:tmp rec.s set value "기록 시작 전"
data modify storage museum:tmp rec merge value {dt:"",dw:""}
execute if score #ckF museum.stat matches 1 unless data storage museum:log {pre:1b} run function museum:clock/stamp
