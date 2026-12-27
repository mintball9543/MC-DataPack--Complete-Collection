scoreboard players operation #ckL museum.stat = #ckL museum.tmp
scoreboard players operation #e museum.tmp = #ckL museum.tmp
scoreboard players remove #e museum.tmp 11017
scoreboard players operation #yy museum.tmp = #e museum.tmp
scoreboard players operation #x museum.tmp = #e museum.tmp
scoreboard players set #k museum.tmp 1460
scoreboard players operation #x museum.tmp /= #k museum.tmp
scoreboard players operation #yy museum.tmp -= #x museum.tmp
scoreboard players operation #x museum.tmp = #e museum.tmp
scoreboard players set #k museum.tmp 36524
scoreboard players operation #x museum.tmp /= #k museum.tmp
scoreboard players operation #yy museum.tmp += #x museum.tmp
scoreboard players operation #x museum.tmp = #e museum.tmp
scoreboard players set #k museum.tmp 146096
scoreboard players operation #x museum.tmp /= #k museum.tmp
scoreboard players operation #yy museum.tmp -= #x museum.tmp
scoreboard players set #k museum.tmp 365
scoreboard players operation #yy museum.tmp /= #k museum.tmp
scoreboard players operation #x museum.tmp = #yy museum.tmp
scoreboard players set #k museum.tmp 365
scoreboard players operation #x museum.tmp *= #k museum.tmp
scoreboard players operation #e museum.tmp -= #x museum.tmp
scoreboard players operation #x museum.tmp = #yy museum.tmp
scoreboard players set #k museum.tmp 4
scoreboard players operation #x museum.tmp /= #k museum.tmp
scoreboard players operation #e museum.tmp -= #x museum.tmp
scoreboard players operation #x museum.tmp = #yy museum.tmp
scoreboard players set #k museum.tmp 100
scoreboard players operation #x museum.tmp /= #k museum.tmp
scoreboard players operation #e museum.tmp += #x museum.tmp
scoreboard players operation #mo museum.tmp = #e museum.tmp
scoreboard players set #k museum.tmp 5
scoreboard players operation #mo museum.tmp *= #k museum.tmp
scoreboard players add #mo museum.tmp 2
scoreboard players set #k museum.tmp 153
scoreboard players operation #mo museum.tmp /= #k museum.tmp
scoreboard players operation #x museum.tmp = #mo museum.tmp
scoreboard players set #k museum.tmp 153
scoreboard players operation #x museum.tmp *= #k museum.tmp
scoreboard players add #x museum.tmp 2
scoreboard players set #k museum.tmp 5
scoreboard players operation #x museum.tmp /= #k museum.tmp
scoreboard players operation #e museum.tmp -= #x museum.tmp
scoreboard players add #e museum.tmp 1
scoreboard players add #mo museum.tmp 3
scoreboard players add #yy museum.tmp 2000
execute if score #mo museum.tmp matches 13.. run scoreboard players add #yy museum.tmp 1
execute if score #mo museum.tmp matches 13.. run scoreboard players remove #mo museum.tmp 12
execute store result storage museum:tmp ld.y int 1 run scoreboard players get #yy museum.tmp
execute store result storage museum:tmp ld.m int 1 run scoreboard players get #mo museum.tmp
execute store result storage museum:tmp ld.d int 1 run scoreboard players get #e museum.tmp
function museum:clock/date2 with storage museum:tmp ld
function museum:clock/date3 with storage museum:tmp ld
