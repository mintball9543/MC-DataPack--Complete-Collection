execute store result score #ckC museum.tmp run stopwatch query museum:clock 1
execute unless score #ckT0 museum.stat matches 1.. run return 0
scoreboard players operation #ckT museum.stat = #ckT0 museum.stat
scoreboard players operation #ckT museum.stat += #ckC museum.tmp
scoreboard players operation #ckT museum.stat -= #ckC0 museum.stat
