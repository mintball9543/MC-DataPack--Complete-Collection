scoreboard players operation #lt museum.tmp = #ckT museum.stat
scoreboard players add #lt museum.tmp 32400
scoreboard players operation #lt museum.tmp %= #c86400 museum.stat
scoreboard players operation #lh museum.tmp = #lt museum.tmp
scoreboard players operation #lh museum.tmp /= #c3600 museum.stat
scoreboard players operation #lt museum.tmp %= #c3600 museum.stat
scoreboard players operation #lt museum.tmp /= #c60 museum.stat
execute store result storage museum:tmp lc.h int 1 run scoreboard players get #lh museum.tmp
execute store result storage museum:tmp lc.m int 1 run scoreboard players get #lt museum.tmp
data modify storage museum:tmp lc.date set from storage museum:clk date
function museum:clock/now2 with storage museum:tmp lc
function museum:clock/now3 with storage museum:tmp lc
