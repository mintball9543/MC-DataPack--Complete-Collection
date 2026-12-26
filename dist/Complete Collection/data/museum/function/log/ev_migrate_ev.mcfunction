data modify storage museum:tmp ms set value {l:"",k:"",id:""}
data modify storage museum:tmp ms.id set from storage museum:tmp mw[0].item.id
data modify storage museum:tmp ms.k set from storage museum:tmp mw[0].description.contents[1].translate
execute if data storage museum:tmp {mc:"아"} run function museum:log/ev_migrate_i
execute if data storage museum:tmp {mc:"몹"} run function museum:log/ev_migrate_m
