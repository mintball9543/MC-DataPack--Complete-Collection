data modify storage museum:tmp pg set value {}
scoreboard players operation #S museum.tmp = #v museum.tmp
scoreboard players remove #S museum.tmp 10000000
scoreboard players set #L museum.tmp 0
scoreboard players set #wl museum.tmp 3200000
data modify storage museum:tmp sq set value {raw:"",out:""}
scoreboard players operation #c museum.tmp = #S museum.tmp
scoreboard players set #k museum.tmp 160000
scoreboard players operation #c museum.tmp /= #k museum.tmp
scoreboard players set #k museum.tmp 20
scoreboard players operation #c museum.tmp %= #k museum.tmp
execute if score #c museum.tmp matches 1.. run scoreboard players set #wl museum.tmp 160000
execute if score #c museum.tmp matches 1.. run scoreboard players add #L museum.tmp 1
execute if score #c museum.tmp matches 1.. run function museum:cho/addch
scoreboard players operation #c museum.tmp = #S museum.tmp
scoreboard players set #k museum.tmp 8000
scoreboard players operation #c museum.tmp /= #k museum.tmp
scoreboard players set #k museum.tmp 20
scoreboard players operation #c museum.tmp %= #k museum.tmp
execute if score #c museum.tmp matches 1.. run scoreboard players set #wl museum.tmp 8000
execute if score #c museum.tmp matches 1.. run scoreboard players add #L museum.tmp 1
execute if score #c museum.tmp matches 1.. run function museum:cho/addch
scoreboard players operation #c museum.tmp = #S museum.tmp
scoreboard players set #k museum.tmp 400
scoreboard players operation #c museum.tmp /= #k museum.tmp
scoreboard players set #k museum.tmp 20
scoreboard players operation #c museum.tmp %= #k museum.tmp
execute if score #c museum.tmp matches 1.. run scoreboard players set #wl museum.tmp 400
execute if score #c museum.tmp matches 1.. run scoreboard players add #L museum.tmp 1
execute if score #c museum.tmp matches 1.. run function museum:cho/addch
scoreboard players operation #c museum.tmp = #S museum.tmp
scoreboard players set #k museum.tmp 20
scoreboard players operation #c museum.tmp /= #k museum.tmp
scoreboard players set #k museum.tmp 20
scoreboard players operation #c museum.tmp %= #k museum.tmp
execute if score #c museum.tmp matches 1.. run scoreboard players set #wl museum.tmp 20
execute if score #c museum.tmp matches 1.. run scoreboard players add #L museum.tmp 1
execute if score #c museum.tmp matches 1.. run function museum:cho/addch
scoreboard players operation #c museum.tmp = #S museum.tmp
scoreboard players set #k museum.tmp 1
scoreboard players operation #c museum.tmp /= #k museum.tmp
scoreboard players set #k museum.tmp 20
scoreboard players operation #c museum.tmp %= #k museum.tmp
execute if score #c museum.tmp matches 1.. run scoreboard players set #wl museum.tmp 1
execute if score #c museum.tmp matches 1.. run scoreboard players add #L museum.tmp 1
execute if score #c museum.tmp matches 1.. run function museum:cho/addch
execute if score #L museum.tmp matches 0 run scoreboard players set #wn museum.tmp 160000
execute if score #L museum.tmp matches 1 run scoreboard players set #wn museum.tmp 8000
execute if score #L museum.tmp matches 2 run scoreboard players set #wn museum.tmp 400
execute if score #L museum.tmp matches 3 run scoreboard players set #wn museum.tmp 20
execute if score #L museum.tmp matches 4 run scoreboard players set #wn museum.tmp 1
scoreboard players operation #bk museum.tmp = #S museum.tmp
scoreboard players operation #k museum.tmp = #wl museum.tmp
scoreboard players set #t museum.tmp 20
execute if score #L museum.tmp matches 1.. run scoreboard players operation #k museum.tmp *= #t museum.tmp
scoreboard players operation #bk museum.tmp /= #k museum.tmp
scoreboard players operation #bk museum.tmp *= #k museum.tmp
scoreboard players add #bk museum.tmp 10000000
execute store result storage museum:tmp pg.bk int 1 run scoreboard players get #bk museum.tmp
scoreboard players operation #base museum.tmp = #S museum.tmp
scoreboard players add #base museum.tmp 10000000
data modify storage museum:tmp kb set value [{text:""}]
function museum:gen/cho_keys
data modify storage museum:tmp res set value []
execute unless data storage museum:tmp sq{out:""} run function museum:search/lookup with storage museum:tmp sq
function museum:cho/show
