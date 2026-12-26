$execute if data storage museum:log map."$(t):$(id)" run return run data modify storage museum:log last set from storage museum:log map."$(t):$(id)".s
$data modify storage museum:tmp rec set value {t:"$(t)",id:"$(id)",k:"$(k)",item:$(item),label:"$(label)"}
function museum:log/stamp
function museum:log/write with storage museum:tmp rec
function museum:log/event
