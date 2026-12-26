scoreboard players reset @s museum.left
scoreboard players operation @s museum.ses = #session museum.stat
execute unless score @s museum.pid matches 1.. run function museum:join/new_pid
tag @s add museum.joined
