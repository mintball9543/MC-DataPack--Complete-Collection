scoreboard players set #k museum.tmp 1000
scoreboard players operation #cat museum.tmp = #v museum.tmp
scoreboard players remove #cat museum.tmp 5000
scoreboard players operation #p museum.tmp = #cat museum.tmp
scoreboard players operation #cat museum.tmp /= #k museum.tmp
scoreboard players operation #p museum.tmp %= #k museum.tmp
scoreboard players operation #base museum.tmp = #v museum.tmp
scoreboard players operation #base museum.tmp -= #p museum.tmp
scoreboard players set #size museum.tmp 30
data modify storage museum:tmp list set value []
data modify storage museum:tmp lt set value {}
execute store result storage museum:tmp lt.n0 int 1 if data storage museum:log list[]
execute store result storage museum:tmp lt.n1 int 1 if data storage museum:log list[{t:"a"}]
execute store result storage museum:tmp lt.n2 int 1 if data storage museum:log list[{t:"i"}]
execute store result storage museum:tmp lt.n3 int 1 if data storage museum:log list[{t:"m"}]
execute if score #cat museum.tmp matches 0 run function museum:ui/log_cat0 with storage museum:tmp lt
execute if score #cat museum.tmp matches 1 run function museum:ui/log_cat1 with storage museum:tmp lt
execute if score #cat museum.tmp matches 2 run function museum:ui/log_cat2 with storage museum:tmp lt
execute if score #cat museum.tmp matches 3 run function museum:ui/log_cat3 with storage museum:tmp lt
function museum:ui/list_page
