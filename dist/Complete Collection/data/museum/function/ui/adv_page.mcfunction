scoreboard players operation #p museum.tmp = #v museum.tmp
scoreboard players remove #p museum.tmp 1000
scoreboard players set #size museum.tmp 20
scoreboard players set #base museum.tmp 1000
data modify storage museum:tmp list set value []
function museum:gen/adv_list
data modify storage museum:tmp pg set value {title:"남은 발전과제",sub:"아직 달성하지 못한 발전과제:",empty:"★ 모두 완료했습니다! ★"}
function museum:ui/list_page
