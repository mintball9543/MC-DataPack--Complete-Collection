data remove storage museum:tmp um
data modify storage museum:tmp um.id set from entity @s SelectedItem.id
execute unless data storage museum:tmp um.id run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"기록을 취소할 아이템을 손에 들고 누르세요.","color":"red"}]
execute if data storage museum:tmp um.id run function museum:admin/unmark with storage museum:tmp um
execute if entity @s[type=minecraft:player] run dialog clear @s
