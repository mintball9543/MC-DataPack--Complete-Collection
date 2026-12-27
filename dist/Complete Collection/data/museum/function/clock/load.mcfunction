execute unless entity @a run scoreboard players set #ckF museum.stat 0
execute store result score #ckC0 museum.stat run stopwatch query museum:clock 1
execute if score #ckT museum.stat matches 1.. run scoreboard players operation #ckT0 museum.stat = #ckT museum.stat
