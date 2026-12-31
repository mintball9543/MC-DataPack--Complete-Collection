scoreboard players operation @s museum.pth = @s museum.pt
scoreboard players operation @s museum.pth /= #c72000 museum.stat
scoreboard players operation @s museum.ptm = @s museum.pt
scoreboard players operation @s museum.ptm %= #c72000 museum.stat
scoreboard players operation @s museum.ptm /= #c1200 museum.stat
scoreboard players operation #f museum.tmp = @s museum.pt
data modify storage museum:tmp pf set value {l:"전체 "}
execute if score #ckF museum.stat matches 1 if score @s museum.day = #ckD museum.stat run function museum:pt/tab_today
function museum:pt/hm
data modify storage museum:tmp pf.t set from storage museum:tmp hm
function museum:pt/fmt with storage museum:tmp pf
