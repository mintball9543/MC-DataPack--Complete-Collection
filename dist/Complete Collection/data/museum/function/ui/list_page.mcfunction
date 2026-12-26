execute store result score #len museum.tmp run data get storage museum:tmp list
scoreboard players operation #pages museum.tmp = #len museum.tmp
scoreboard players operation #pages museum.tmp += #size museum.tmp
scoreboard players remove #pages museum.tmp 1
scoreboard players operation #pages museum.tmp /= #size museum.tmp
execute if score #pages museum.tmp matches ..0 run scoreboard players set #pages museum.tmp 1
execute if score #p museum.tmp > #pages museum.tmp run scoreboard players operation #p museum.tmp = #pages museum.tmp
execute if score #p museum.tmp matches ..0 run scoreboard players set #p museum.tmp 1
scoreboard players operation #i museum.tmp = #p museum.tmp
scoreboard players remove #i museum.tmp 1
scoreboard players operation #i museum.tmp *= #size museum.tmp
scoreboard players operation #end museum.tmp = #i museum.tmp
scoreboard players operation #end museum.tmp += #size museum.tmp
execute if score #end museum.tmp > #len museum.tmp run scoreboard players operation #end museum.tmp = #len museum.tmp
execute store result storage museum:tmp pg.len int 1 run scoreboard players get #len museum.tmp
function museum:ui/page_header with storage museum:tmp pg
execute if data storage museum:tmp pg.tabs run data modify storage museum:tmp pg.body append from storage museum:tmp pg.tabs
function museum:ui/page_loop
execute if score #len museum.tmp matches 0 run function museum:ui/page_empty with storage museum:tmp pg
data modify storage museum:tmp pg.body append value {"type":"minecraft:plain_message","width":320,"contents":[{"text":""},{"text":"메뉴","color":"aqua","underlined":true,"click_event":{"action":"run_command","command":"/trigger museum set 1"}},{"text":"   "},{"text":"이름 검색","color":"aqua","underlined":true,"click_event":{"action":"run_command","command":"/trigger museum set 10000000"}},{"text":"   "},{"text":"닫기","color":"gray","underlined":true,"click_event":{"action":"run_command","command":"/trigger museum set 9"}}]}
execute store result storage museum:tmp pg.p int 1 run scoreboard players get #p museum.tmp
execute store result storage museum:tmp pg.pages int 1 run scoreboard players get #pages museum.tmp
scoreboard players operation #t museum.tmp = #p museum.tmp
execute if score #t museum.tmp matches 2.. run scoreboard players remove #t museum.tmp 1
scoreboard players operation #t museum.tmp += #base museum.tmp
execute store result storage museum:tmp pg.prev int 1 run scoreboard players get #t museum.tmp
scoreboard players operation #t museum.tmp = #p museum.tmp
execute if score #t museum.tmp < #pages museum.tmp run scoreboard players add #t museum.tmp 1
scoreboard players operation #t museum.tmp += #base museum.tmp
execute store result storage museum:tmp pg.next int 1 run scoreboard players get #t museum.tmp
function museum:ui/page_show with storage museum:tmp pg
