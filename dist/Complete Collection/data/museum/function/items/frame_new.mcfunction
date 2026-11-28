tag @s add museum.seen
data remove storage museum:tmp f
data modify storage museum:tmp f.id set from entity @s Item.id
execute if data storage museum:tmp f.id run function museum:items/lookup with storage museum:tmp f
