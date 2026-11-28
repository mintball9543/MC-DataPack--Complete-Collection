schedule function museum:draw 10t replace
execute at @e[type=minecraft:marker,tag=museum.p1] run particle minecraft:happy_villager ~0.5 ~0.5 ~0.5 0.25 0.25 0.25 0 4 force @a
execute if score #show_areas museum.cfg matches 1 as @e[type=minecraft:marker,tag=museum.box] at @s run function museum:area/draw
