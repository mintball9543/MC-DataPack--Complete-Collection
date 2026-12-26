execute store result storage museum:tmp ms.q int 1 run scoreboard players get #mgi museum.tmp
scoreboard players remove #mgi museum.tmp 1
function museum:log/ev_migrate_label with storage museum:tmp ms
data modify storage museum:log ev.i append from storage museum:tmp ms
