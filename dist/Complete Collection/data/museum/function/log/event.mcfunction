execute if data storage museum:tmp rec{t:"a"} run return 0
data modify storage museum:tmp rec.l set value ""
execute if data storage museum:tmp rec{t:"i"} run data modify storage museum:tmp rec.l set string storage museum:tmp rec.label 4
execute if data storage museum:tmp rec{t:"m"} run data modify storage museum:tmp rec.l set string storage museum:tmp rec.label 2
function museum:log/event_num with storage museum:tmp rec
function museum:log/event_put with storage museum:tmp rec
