particle minecraft:dust{color:[1.0,0.72,0.0],scale:1.3} ~ ~ ~ 0 0 0 0 1 force @a
scoreboard players remove #n museum.tmp 1
execute if score #n museum.tmp matches 0.. positioned ~ ~ ~1 run function museum:area/ez
