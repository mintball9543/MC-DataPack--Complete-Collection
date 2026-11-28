execute store result score #len museum.tmp run data get storage museum:tmp res
scoreboard players operation #end museum.tmp = #len museum.tmp
execute if score #end museum.tmp matches 51.. run scoreboard players set #end museum.tmp 50
data modify storage museum:tmp pg set value {}
data modify storage museum:tmp pg.q set from storage museum:tmp sq.raw
execute store result storage museum:tmp pg.len int 1 run scoreboard players get #len museum.tmp
function museum:search/header with storage museum:tmp pg
scoreboard players set #i museum.tmp 0
function museum:search/loop
execute if score #len museum.tmp matches 0 run data modify storage museum:tmp pg.body append value {type:"minecraft:plain_message",width:300,contents:{text:"검색 결과가 없습니다. 더 짧게, 띄어쓰기 없이 입력해 보세요.",color:"gray"}}
execute if score #len museum.tmp matches 51.. run data modify storage museum:tmp pg.body append value {type:"minecraft:plain_message",width:300,contents:{text:"결과가 많아 앞의 50개만 표시했습니다. 더 자세히 입력해 보세요.",color:"gray"}}
function museum:search/show_dialog with storage museum:tmp pg
