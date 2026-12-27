$data modify storage museum:tmp hm set value "$(m)분"
$execute if score #fh museum.tmp matches 1.. run data modify storage museum:tmp hm set value "$(h)시간 $(m)분"
