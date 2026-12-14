data remove storage museum:tmp um
data modify storage museum:tmp um.id set from entity @s Item.id
execute if predicate {"type":"minecraft:entity_properties","entity":"this","predicate":{"minecraft:location":{"structures":"minecraft:end_city"}}} run return run function museum:items/legacy_natural with storage museum:tmp um
tag @s add museum.placed
function museum:items/legacy_confirm with storage museum:tmp um
function museum:items/frame_new
