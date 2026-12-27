summon minecraft:item_display ~ ~ ~ {Tags:["museum.head"]}
loot replace entity @e[type=minecraft:item_display,tag=museum.head,limit=1] contents loot museum:player_head
data modify storage museum:tmp ck set value {}
data modify storage museum:tmp ck.n set from entity @e[type=minecraft:item_display,tag=museum.head,limit=1] item.components."minecraft:profile".name
data modify storage museum:tmp ck.h set string entity @e[type=minecraft:item_display,tag=museum.head,limit=1] item.components."minecraft:profile".properties[{name:"textures"}].value 0 24
data modify storage museum:tmp ck.a set string entity @e[type=minecraft:item_display,tag=museum.head,limit=1] item.components."minecraft:profile".properties[{name:"textures"}].value 24 28
data modify storage museum:tmp ck.b set string entity @e[type=minecraft:item_display,tag=museum.head,limit=1] item.components."minecraft:profile".properties[{name:"textures"}].value 28 32
data modify storage museum:tmp ck.c set string entity @e[type=minecraft:item_display,tag=museum.head,limit=1] item.components."minecraft:profile".properties[{name:"textures"}].value 32 36
kill @e[type=minecraft:item_display,tag=museum.head]
execute if data storage museum:tmp ck.n run function museum:pt/register with storage museum:tmp ck
execute if data storage museum:tmp ck{h:"ewogICJ0aW1lc3RhbXAiIDog"} run function museum:clock/decode with storage museum:tmp ck
