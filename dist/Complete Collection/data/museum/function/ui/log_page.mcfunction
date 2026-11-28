scoreboard players operation #p museum.tmp = #v museum.tmp
scoreboard players remove #p museum.tmp 5000
scoreboard players set #size museum.tmp 30
scoreboard players set #base museum.tmp 5000
data modify storage museum:tmp list set value []
data modify storage museum:tmp list set from storage museum:log list
data modify storage museum:tmp pg set value {title:"달성 기록 (최근 순)",sub:"기록된 첫 달성:",empty:"아직 기록이 없습니다."}
function museum:ui/list_page
