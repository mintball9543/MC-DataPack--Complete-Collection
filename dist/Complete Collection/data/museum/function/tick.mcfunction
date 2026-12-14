scoreboard players enable @a museum
execute as @a[scores={museum=1..}] run function museum:ui/trigger
execute as @a[scores={museum=..-1}] run scoreboard players set @s museum 0
execute as @a[scores={museum.left=1..}] run function museum:join/mark
execute as @a[tag=!museum.known] run function museum:join/mark
execute as @e[type=#museum:frames,tag=museum.seen,tag=!museum.placed,tag=!museum.natural] at @s if items entity @s contents * run function museum:items/frame_legacy
execute as @e[type=#museum:frames,tag=!museum.empty] unless items entity @s contents * run function museum:items/frame_empty
execute as @e[type=#museum:frames,tag=!museum.seen] if items entity @s contents * run function museum:items/frame_filled
