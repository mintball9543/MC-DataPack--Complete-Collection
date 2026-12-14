$data modify storage museum:data team.a."$(id)" set value 1b
$execute if entity @a[advancements={$(id)=false},limit=1] run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"공유: ","color":"gray"},{"translate":"$(t)","color":"yellow"},{"text":" 발전과제가 모두에게 지급됩니다.","color":"gray"}]
