scoreboard players add @s museum.got 1
execute unless entity @s[tag=museum.joined] run return 0
$data modify storage museum:tmp gv set value {k:"$(k)"}
execute store result storage museum:tmp gv.p int 1 run scoreboard players get @s museum.pid
function museum:adv/gave_add with storage museum:tmp gv
