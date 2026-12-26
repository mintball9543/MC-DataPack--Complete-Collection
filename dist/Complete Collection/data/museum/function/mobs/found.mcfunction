$execute if data storage museum:data mobs."$(id)" run return 0
$data modify storage museum:data mobs."$(id)" set value 1b
scoreboard players add #mobs museum.stat 1
$function museum:log/record_with {t:"m",id:"$(id)",k:"$(k)",item:{id:"$(icon)"},label:"몹 #$(n)  "}
$execute if score #announce museum.cfg matches 1 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"#$(n) ","color":"gray"},{"translate":"$(k)","fallback":"$(id)","color":"aqua"},{"text":" 전시 완료 ","color":"green"},{"text":"(","color":"gray"},{"score":{"name":"#mobs","objective":"museum.stat"},"color":"gray"},{"text":"/","color":"gray"},{"score":{"name":"#mobs_total","objective":"museum.stat"},"color":"gray"},{"text":")","color":"gray"},{"text":"  ⏱ ","color":"dark_gray"},{"nbt":"last","storage":"museum:log","color":"dark_aqua"}]
execute if score #mobs museum.stat = #mobs_total museum.stat run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"★ 모든 몹 전시 완료! 축하합니다! ★","color":"light_purple","bold":true}]
