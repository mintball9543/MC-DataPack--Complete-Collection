$execute unless data storage museum:data found."$(id)" run return run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"기록되지 않은 아이템입니다: $(id)","color":"red"}]
$function museum:items/unrecord {id:"$(id)"}
