execute store result score #ann museum.tmp run gamerule show_advancement_messages
gamerule show_advancement_messages false
$advancement grant @a only $(id)
execute if score #ann museum.tmp matches 1 run gamerule show_advancement_messages true
$tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"공유: ","color":"gray"},{"translate":"$(t)","color":"yellow"},{"text":" 발전과제가 모두에게 지급되었습니다.","color":"gray"}]
