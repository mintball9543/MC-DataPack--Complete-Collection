$data remove storage museum:log list[{item:{id:"$(id)"},description:{contents:[{translate:"$(k)"}]}}]
$tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"기록 취소: ","color":"yellow"},{"translate":"$(k)","fallback":"$(id)","color":"aqua"}]
