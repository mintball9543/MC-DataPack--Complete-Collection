$data modify storage museum:tmp cur set from storage museum:search e."$(r)"
data modify storage museum:tmp cur.mark set value "✘"
data modify storage museum:tmp cur.mc set value "red"
execute if data storage museum:tmp cur{t:"i"} run function museum:search/st_item with storage museum:tmp cur
execute if data storage museum:tmp cur{t:"m"} run function museum:search/st_mob with storage museum:tmp cur
execute if data storage museum:tmp cur{t:"a"} run function museum:search/st_adv with storage museum:tmp cur
data modify storage museum:tmp cur.when set value ""
function museum:search/when with storage museum:tmp cur
function museum:search/append with storage museum:tmp cur
