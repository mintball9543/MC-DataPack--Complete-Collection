scoreboard players operation #fh museum.tmp = #f museum.tmp
scoreboard players operation #fh museum.tmp /= #c72000 museum.stat
scoreboard players operation #f museum.tmp %= #c72000 museum.stat
scoreboard players operation #f museum.tmp /= #c1200 museum.stat
execute store result storage museum:tmp hq.h int 1 run scoreboard players get #fh museum.tmp
execute store result storage museum:tmp hq.m int 1 run scoreboard players get #f museum.tmp
function museum:pt/hm2 with storage museum:tmp hq
