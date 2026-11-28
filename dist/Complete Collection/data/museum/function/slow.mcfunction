schedule function museum:slow 20t replace
execute as @e[type=minecraft:marker,tag=museum.area,tag=!museum.box] at @s run function museum:admin/area_migrate
execute as @e[type=minecraft:marker,tag=museum.box] at @s run function museum:mobs/scan_area
function museum:gen/log_adv
execute as @a run function museum:pt/update
execute if score #shared museum.cfg matches 1 run function museum:adv/sync
