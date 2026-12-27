function museum:gen/adv_count
data modify storage museum:tmp m set value {mode:"개인 모드",area_note:""}
execute if score #shared museum.cfg matches 1 run data modify storage museum:tmp m.mode set value "공유 모드"
execute store result storage museum:tmp m.adv int 1 run scoreboard players get @s museum.adv
execute store result storage museum:tmp m.adv_total int 1 run scoreboard players get #adv_total museum.stat
execute store result storage museum:tmp m.items int 1 run scoreboard players get #items museum.stat
execute store result storage museum:tmp m.items_total int 1 run scoreboard players get #items_total museum.stat
execute store result storage museum:tmp m.mobs int 1 run scoreboard players get #mobs museum.stat
execute store result storage museum:tmp m.mobs_total int 1 run scoreboard players get #mobs_total museum.stat
execute store result storage museum:tmp m.areas int 1 if entity @e[type=minecraft:marker,tag=museum.area]
execute unless entity @e[type=minecraft:marker,tag=museum.area] run data modify storage museum:tmp m.area_note set value "  ※ 전시 구역 없음 — 설정에서 추가하세요"
scoreboard players operation #adv museum.tmp = @s museum.adv
scoreboard players operation #adv museum.tmp *= #c100 museum.stat
execute if score #adv_total museum.stat matches 1.. run scoreboard players operation #adv museum.tmp /= #adv_total museum.stat
execute store result storage museum:tmp m.adv_pct int 1 run scoreboard players get #adv museum.tmp
scoreboard players operation #adv museum.tmp /= #c10 museum.stat
execute store result storage museum:tmp m.adv_bar int 1 run scoreboard players get #adv museum.tmp
scoreboard players operation #items museum.tmp = #items museum.stat
scoreboard players operation #items museum.tmp *= #c100 museum.stat
execute if score #items_total museum.stat matches 1.. run scoreboard players operation #items museum.tmp /= #items_total museum.stat
execute store result storage museum:tmp m.items_pct int 1 run scoreboard players get #items museum.tmp
scoreboard players operation #items museum.tmp /= #c10 museum.stat
execute store result storage museum:tmp m.items_bar int 1 run scoreboard players get #items museum.tmp
scoreboard players operation #mobs museum.tmp = #mobs museum.stat
scoreboard players operation #mobs museum.tmp *= #c100 museum.stat
execute if score #mobs_total museum.stat matches 1.. run scoreboard players operation #mobs museum.tmp /= #mobs_total museum.stat
execute store result storage museum:tmp m.mobs_pct int 1 run scoreboard players get #mobs museum.tmp
scoreboard players operation #mobs museum.tmp /= #c10 museum.stat
execute store result storage museum:tmp m.mobs_bar int 1 run scoreboard players get #mobs museum.tmp
scoreboard players set #el museum.tmp 0
execute store result score #el museum.tmp run stopwatch query museum:play 1
scoreboard players operation #d museum.tmp = #el museum.tmp
scoreboard players operation #d museum.tmp /= #c86400 museum.stat
scoreboard players operation #h museum.tmp = #el museum.tmp
scoreboard players operation #h museum.tmp %= #c86400 museum.stat
scoreboard players operation #h museum.tmp /= #c3600 museum.stat
scoreboard players operation #m museum.tmp = #el museum.tmp
scoreboard players operation #m museum.tmp %= #c3600 museum.stat
scoreboard players operation #m museum.tmp /= #c60 museum.stat
execute store result storage museum:tmp m.ed int 1 run scoreboard players get #d museum.tmp
execute store result storage museum:tmp m.eh int 1 run scoreboard players get #h museum.tmp
execute store result storage museum:tmp m.em int 1 run scoreboard players get #m museum.tmp
execute store result score #gd museum.tmp run time query gametime
scoreboard players operation #gd museum.tmp /= #c24000 museum.stat
scoreboard players add #gd museum.tmp 1
execute store result storage museum:tmp m.gd int 1 run scoreboard players get #gd museum.tmp
function museum:pt/update
execute store result storage museum:tmp m.ph int 1 run scoreboard players get @s museum.pth
execute store result storage museum:tmp m.pm int 1 run scoreboard players get @s museum.ptm
data modify storage museum:tmp m.td set value ""
execute if score #ckF museum.stat matches 1 if score @s museum.day = #ckD museum.stat run function museum:ui/menu_today
function museum:ui/menu_bars with storage museum:tmp m
