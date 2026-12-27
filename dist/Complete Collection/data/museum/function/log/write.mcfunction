$data modify storage museum:log map."$(t):$(id)" set value {s:"$(s)",gd:$(gd),dt:"$(dt)"}
$data modify storage museum:log list insert 0 value {"t":"$(t)","type":"minecraft:item","item":$(item),"description":{"contents":[{"text":"$(label)  ","color":"gray"},{"translate":"$(k)","color":"white"},{"text":"\n$(dw)⏱ $(s) · 게임 $(gd)일차","color":"dark_aqua"}],"width":300},"show_tooltip":false}
data modify storage museum:log last set from storage museum:tmp rec.s
