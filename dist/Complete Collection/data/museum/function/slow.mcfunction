schedule function museum:slow 20t replace
function museum:clock/tick
execute as @a[tag=museum.joined] at @s run function museum:clock/read
execute as @a[tag=!museum.reg] at @s run function museum:clock/read
execute if score #ckF museum.stat matches 1 run function museum:clock/day
execute as @e[type=minecraft:marker,tag=museum.area,tag=!museum.box] at @s run function museum:admin/area_migrate
execute as @e[type=minecraft:marker,tag=museum.box] at @s run function museum:mobs/scan_area
execute as @e[type=#museum:frames,tag=museum.placed] unless items entity @s contents * run function museum:items/frame_empty
function museum:gen/log_adv
execute as @a run function museum:pt/update
scoreboard players set @a museum.got 0
data remove storage museum:tmp got
execute if score #shared museum.cfg matches 1 run function museum:adv/sync
execute as @a[tag=museum.joined] run function museum:join/summary
scoreboard players operation @a museum.li = #qi museum.stat
scoreboard players operation @a museum.lm = #qm museum.stat
