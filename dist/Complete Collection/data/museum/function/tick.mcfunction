scoreboard players enable @a museum
execute as @a[scores={museum=1..}] run function museum:ui/trigger
execute as @a[scores={museum=..-1}] run scoreboard players set @s museum 0
execute as @a[scores={museum.left=1..}] run function museum:join/mark
execute as @a[tag=!museum.known] run function museum:join/mark
execute as @a unless score @s museum.ses = #session museum.stat run function museum:join/mark
execute as @e[type=#museum:frames,tag=!museum.placed] run function museum:items/watch
