scoreboard players operation @s museum.pth = @s museum.pt
scoreboard players operation @s museum.pth /= #c72000 museum.stat
scoreboard players operation @s museum.ptm = @s museum.pt
scoreboard players operation @s museum.ptm %= #c72000 museum.stat
scoreboard players operation @s museum.ptm /= #c1200 museum.stat
execute store result storage museum:tmp pt.h int 1 run scoreboard players get @s museum.pth
execute store result storage museum:tmp pt.m int 1 run scoreboard players get @s museum.ptm
function museum:pt/fmt with storage museum:tmp pt
