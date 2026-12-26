$data remove storage museum:data found."$(id)"
scoreboard players remove #items museum.stat 1
$data remove storage museum:log map."i:$(id)"
$data remove storage museum:log ev.i[{id:"$(id)"}]
$data modify storage museum:tmp um set from storage museum:data item_index."$(id)"
function museum:items/unrecord2 with storage museum:tmp um
