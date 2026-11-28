data modify storage museum:tmp s set value {shared:"꺼짐",name:"꺼짐",ann:"꺼짐",show:"꺼짐",pttab:"꺼짐"}
execute if score #show_areas museum.cfg matches 1 run data modify storage museum:tmp s.show set value "켜짐"
execute if score #pt_tab museum.cfg matches 1 run data modify storage museum:tmp s.pttab set value "켜짐"
execute if score #shared museum.cfg matches 1 run data modify storage museum:tmp s.shared set value "켜짐"
execute if score #need_name museum.cfg matches 1 run data modify storage museum:tmp s.name set value "켜짐"
execute if score #announce museum.cfg matches 1 run data modify storage museum:tmp s.ann set value "켜짐"
execute store result storage museum:tmp s.areas int 1 if entity @e[type=minecraft:marker,tag=museum.area]
function museum:ui/settings_show with storage museum:tmp s
