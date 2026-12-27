$execute store result score #tt museum.tmp run scoreboard players get $(n) museum.pt
$data modify storage museum:tmp rw set value {n:"$(n)",o:"○",c:"gray",d:"–"}
$execute if entity @a[name=$(n)] run data modify storage museum:tmp rw merge value {o:"●",c:"green"}
scoreboard players set #f museum.tmp 0
$execute if score $(n) museum.day = #ckD museum.stat run scoreboard players operation #f museum.tmp = $(n) museum.pt
$execute if score $(n) museum.day = #ckD museum.stat run scoreboard players operation #f museum.tmp -= $(n) museum.pb
function museum:pt/hm
execute if score #ckF museum.stat matches 1 run data modify storage museum:tmp rw.d set from storage museum:tmp hm
scoreboard players operation #f museum.tmp = #tt museum.tmp
function museum:pt/hm
data modify storage museum:tmp rw.a set from storage museum:tmp hm
execute store result storage museum:tmp rw.t int 1 run scoreboard players get #tt museum.tmp
scoreboard players set #ix museum.tmp 0
execute store result score #ln museum.tmp run data get storage museum:tmp pl
function museum:ui/playtime_pos
execute store result storage museum:tmp rw.i int 1 run scoreboard players get #ix museum.tmp
function museum:ui/playtime_put with storage museum:tmp rw
