$data remove storage museum:log list[{item:{id:"$(id)"},description:{contents:[{translate:"$(k)"}]}}]
$data remove storage museum:log list[{item:{id:"$(id)"},description:{contents:[{translate:"$(k0)"}]}}]
$tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"기록 취소: ","color":"yellow"},{"text":"$(p)","color":"aqua"},{"translate":"$(k)","fallback":"$(id)","color":"aqua"}]
