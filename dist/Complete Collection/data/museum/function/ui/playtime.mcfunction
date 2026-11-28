tag @s add museum.caller
tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"접속 중인 플레이어의 플레이타임:","color":"yellow"}]
execute as @a run function museum:pt/update
execute as @a run tellraw @a[tag=museum.caller] [{"text":"  - ","color":"gray"},{"selector":"@s","color":"aqua"},{"text":"   "},{"score":{"name":"@s","objective":"museum.pth"},"color":"white"},{"text":"시간 ","color":"white"},{"score":{"name":"@s","objective":"museum.ptm"},"color":"white"},{"text":"분","color":"white"}]
tellraw @s {"text":"  (Tab 키를 누르면 이름 옆에서도 볼 수 있어요)","color":"dark_gray"}
tag @s remove museum.caller
dialog clear @s
