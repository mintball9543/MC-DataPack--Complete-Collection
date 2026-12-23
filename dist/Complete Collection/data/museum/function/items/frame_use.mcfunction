advancement revoke @s only museum:frame_use
execute at @s as @e[type=#museum:frames,tag=!museum.seen,distance=..10] if items entity @s contents * run function museum:items/frame_placed
execute at @s as @e[type=#museum:frames,tag=museum.placed,distance=..10] if items entity @s contents * run function museum:items/frame_new
