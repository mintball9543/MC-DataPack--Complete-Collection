scoreboard objectives add museum trigger "박물관 메뉴"
scoreboard objectives add museum.stat dummy
scoreboard objectives add museum.adv dummy
scoreboard objectives add museum.cfg dummy
scoreboard objectives add museum.tmp dummy
scoreboard objectives add museum.r dummy
scoreboard objectives add museum.dx dummy
scoreboard objectives add museum.dy dummy
scoreboard objectives add museum.dz dummy
scoreboard objectives add museum.pt minecraft.custom:minecraft.play_time "플레이타임"
scoreboard objectives add museum.pth dummy
scoreboard objectives add museum.ptm dummy
scoreboard objectives add museum.got dummy
scoreboard objectives add museum.left minecraft.custom:minecraft.leave_game
scoreboard objectives add museum.li dummy
scoreboard objectives add museum.lm dummy
scoreboard objectives add museum.ses dummy
scoreboard objectives add museum.pid dummy
scoreboard objectives add museum.pb dummy
scoreboard objectives add museum.day dummy
scoreboard players add #session museum.stat 1
scoreboard players operation @a museum.ses = #session museum.stat
execute unless score #shared museum.cfg matches 0..1 run scoreboard players set #shared museum.cfg 0
execute unless score #need_name museum.cfg matches 0..1 run scoreboard players set #need_name museum.cfg 0
execute unless score #announce museum.cfg matches 0..1 run scoreboard players set #announce museum.cfg 1
scoreboard players set #c100 museum.stat 100
scoreboard players set #c10 museum.stat 10
scoreboard players set #c2 museum.stat 2
scoreboard players set #cm1 museum.stat -1
scoreboard players set #c60 museum.stat 60
scoreboard players set #c1200 museum.stat 1200
scoreboard players set #c3600 museum.stat 3600
scoreboard players set #c24000 museum.stat 24000
scoreboard players set #c72000 museum.stat 72000
scoreboard players set #c86400 museum.stat 86400
execute unless score #show_areas museum.cfg matches 0..1 run scoreboard players set #show_areas museum.cfg 0
execute unless score #pt_tab museum.cfg matches 0..1 run scoreboard players set #pt_tab museum.cfg 1
function museum:gen/init_data
function museum:gen/clock_table
function museum:gen/search_index
function museum:gen/recount_items
function museum:gen/recount_mobs
stopwatch create museum:play
stopwatch create museum:clock
function museum:clock/load
execute unless score #logv museum.stat matches 2.. run function museum:log/ev_migrate
execute unless data storage museum:log started run function museum:log/first_install
execute if score #pt_tab museum.cfg matches 1 run scoreboard objectives setdisplay list museum.pt
schedule function museum:slow 20t replace
schedule function museum:draw 10t replace
scoreboard players set #menu_ok museum.tmp 0
execute store success score #menu_ok museum.tmp run function #museum:menu_probe
execute if score #menu_ok museum.tmp matches 0 run tellraw @a [{"text":"[박물관] ","color":"gold"},{"text":"ESC 메뉴 버튼은 월드(서버)를 껐다 켜야 생깁니다. 다른 플레이어는 그 뒤 다시 접속하세요. (/trigger museum 은 지금도 됩니다)","color":"yellow"}]
tellraw @a [{"text":"[Complete Collection] ","color":"gold"},{"text":"v1.1.5 (MC 26.4.x) 로드됨 · ","color":"gray"},{"text":"/trigger museum","color":"yellow","click_event":{"action":"suggest_command","command":"/trigger museum"},"hover_event":{"action":"show_text","value":"클릭하면 채팅창에 입력됩니다"}},{"text":" 으로 메뉴 열기","color":"gray"}]
