scoreboard players operation #p museum.tmp = #v museum.tmp
scoreboard players remove #p museum.tmp 2000
scoreboard players set #size museum.tmp 30
scoreboard players set #base museum.tmp 2000
data modify storage museum:tmp list set value []
function museum:gen/item_list
data modify storage museum:tmp pg set value {title:"남은 아이템",sub:"아직 액자에 전시하지 않은 아이템:",empty:"★ 모두 완료했습니다! ★"}
function museum:ui/list_page
