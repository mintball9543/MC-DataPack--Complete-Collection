execute unless data storage museum:tmp ew[0] run return 0
execute store result score #q museum.tmp run data get storage museum:tmp ew[0].q
execute if score #q museum.tmp <= #lo museum.tmp run return 0
scoreboard players add #cnt museum.tmp 1
execute if score #cnt museum.tmp matches ..20 run function museum:join/hover_line with storage museum:tmp ew[0]
data remove storage museum:tmp ew[0]
function museum:join/collect
