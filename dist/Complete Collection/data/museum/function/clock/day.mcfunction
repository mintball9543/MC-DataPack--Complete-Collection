scoreboard players operation #ckD museum.stat = #ckT museum.stat
scoreboard players add #ckD museum.stat 10800
scoreboard players operation #ckD museum.stat /= #c86400 museum.stat
execute as @a unless score @s museum.day = #ckD museum.stat run function museum:pt/new_day
scoreboard players operation #ckL museum.tmp = #ckT museum.stat
scoreboard players add #ckL museum.tmp 32400
scoreboard players operation #ckL museum.tmp /= #c86400 museum.stat
execute unless score #ckL museum.tmp = #ckL museum.stat run function museum:clock/date
