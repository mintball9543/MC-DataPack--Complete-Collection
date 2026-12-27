data modify storage museum:tmp pl set value []
data modify storage museum:tmp pw set value []
data modify storage museum:tmp pw set from storage museum:play p
function museum:ui/playtime_loop
execute if score #ckF museum.stat matches 1 run function museum:ui/playtime_clock
execute unless score #ckF museum.stat matches 1 run data modify storage museum:tmp pt.body set value [{"type":"minecraft:plain_message","width":320,"contents":{"text":"실제 시각을 아직 알 수 없어서 오늘 플레이타임은 표시할 수 없어요. (정품 인증으로 접속하면 알 수 있어요)","color":"gray"}}]
data modify storage museum:tmp pt.body append from storage museum:tmp pl[]
data modify storage museum:tmp pt.body append value {"type":"minecraft:plain_message","width":320,"contents":{"text":"● 접속 중   ○ 접속하지 않음\n이 기능이 생긴 뒤 한 번이라도 접속한 사람이 표시됩니다.","color":"dark_gray"}}
function museum:ui/playtime_show with storage museum:tmp pt
