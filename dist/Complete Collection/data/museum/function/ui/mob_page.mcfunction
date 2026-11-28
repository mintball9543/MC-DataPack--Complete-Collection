scoreboard players operation #p museum.tmp = #v museum.tmp
scoreboard players remove #p museum.tmp 3000
scoreboard players set #size museum.tmp 30
scoreboard players set #base museum.tmp 3000
data modify storage museum:tmp list set value []
function museum:gen/mob_list
data modify storage museum:tmp pg set value {title:"남은 몹",sub:"아직 전시 구역에 없는 몹:",empty:"★ 모두 완료했습니다! ★"}
function museum:ui/list_page
