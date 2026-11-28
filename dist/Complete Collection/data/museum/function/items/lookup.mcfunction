$execute if data storage museum:data found."$(id)" run return 0
$execute unless data storage museum:data item_index."$(id)" run return 0
$data modify storage museum:data found."$(id)" set value 1b
scoreboard players add #items museum.stat 1
$data modify storage museum:tmp f.info set from storage museum:data item_index."$(id)"
function museum:items/on_found with storage museum:tmp f.info
execute if score #announce museum.cfg matches 1 run function museum:items/announce with storage museum:tmp f.info
execute if score #items museum.stat = #items_total museum.stat run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"★ 모든 아이템 전시 완료! 축하합니다! ★","color":"light_purple","bold":true}]
