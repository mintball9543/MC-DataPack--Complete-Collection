scoreboard players enable @a museum
execute as @a[scores={museum=1..}] run function museum:ui/trigger
execute as @a[scores={museum=..-1}] run scoreboard players set @s museum 0
execute as @e[type=#museum:frames,tag=museum.seen] unless items entity @s contents * run tag @s remove museum.seen
execute as @e[type=#museum:frames,tag=!museum.seen] if items entity @s contents * run function museum:items/frame_new
