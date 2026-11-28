execute store result score #len museum.tmp run data get storage museum:tmp res
scoreboard players operation #end museum.tmp = #len museum.tmp
execute if score #end museum.tmp matches 51.. run scoreboard players set #end museum.tmp 50
data modify storage museum:tmp pg.q set from storage museum:tmp sq.out
execute if data storage museum:tmp sq{out:""} run data modify storage museum:tmp pg.q set value "(아직 없음)"
execute store result storage museum:tmp pg.len int 1 run scoreboard players get #len museum.tmp
data modify storage museum:tmp pg.kb set from storage museum:tmp kb
function museum:cho/header with storage museum:tmp pg
execute if score #L museum.tmp matches 5.. run data modify storage museum:tmp pg.body insert 2 value {type:"minecraft:plain_message",width:320,contents:{text:"초성은 5글자까지 입력할 수 있어요. ⌫ 로 지우세요.",color:"gray"}}
scoreboard players set #i museum.tmp 0
function museum:search/loop
execute if data storage museum:tmp sq{out:""} run data modify storage museum:tmp pg.body append value {type:"minecraft:plain_message",width:320,contents:{text:"찾을 이름의 초성(첫 자음)을 차례로 누르세요.  예) 다이아몬드 → ㄷ ㅇ ㅇ,  유황 → ㅇ ㅎ,  곡괭이 → ㄱ ㄱ ㅇ",color:"gray"}}
execute unless data storage museum:tmp sq{out:""} if score #len museum.tmp matches 0 run data modify storage museum:tmp pg.body append value {type:"minecraft:plain_message",width:300,contents:{text:"결과가 없습니다. ⌫ 로 한 글자 지워 보세요.",color:"gray"}}
execute if score #len museum.tmp matches 51.. run data modify storage museum:tmp pg.body append value {type:"minecraft:plain_message",width:300,contents:{text:"결과가 많아 앞의 50개만 표시했습니다. 초성을 더 눌러 좁혀 보세요.",color:"gray"}}
function museum:cho/show_dialog with storage museum:tmp pg
