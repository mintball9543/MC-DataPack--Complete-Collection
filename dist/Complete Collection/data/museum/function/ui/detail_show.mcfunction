execute store result score #len museum.tmp run data get storage museum:tmp list
scoreboard players remove #len museum.tmp 1
execute store result storage museum:tmp dt.n int 1 run scoreboard players get #len museum.tmp
data modify storage museum:tmp dt.list set from storage museum:tmp list
execute if score #len museum.tmp matches 0 run data modify storage museum:tmp dt.list set value [{text:"★ 모두 완료! ★",color:"gold",bold:true}]
function museum:ui/detail_show2 with storage museum:tmp dt
