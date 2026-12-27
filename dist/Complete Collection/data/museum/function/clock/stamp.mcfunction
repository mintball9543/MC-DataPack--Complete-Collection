function museum:clock/now
data modify storage museum:tmp rec.dt set from storage museum:tmp lc.now
function museum:clock/stamp2 with storage museum:tmp rec
