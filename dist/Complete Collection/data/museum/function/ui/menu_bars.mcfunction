$data modify storage museum:tmp m.af set from storage museum:data bars[$(adv_bar)].f
$data modify storage museum:tmp m.ae set from storage museum:data bars[$(adv_bar)].e
$data modify storage museum:tmp m.if set from storage museum:data bars[$(items_bar)].f
$data modify storage museum:tmp m.ie set from storage museum:data bars[$(items_bar)].e
$data modify storage museum:tmp m.mf set from storage museum:data bars[$(mobs_bar)].f
$data modify storage museum:tmp m.me set from storage museum:data bars[$(mobs_bar)].e
function museum:ui/menu_show with storage museum:tmp m
