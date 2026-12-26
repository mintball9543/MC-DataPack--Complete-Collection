data modify storage museum:tmp mw[0].t set value "a"
data modify storage museum:tmp mc set string storage museum:tmp mw[0].description.contents[0].text 0 1
execute if data storage museum:tmp {mc:"아"} run data modify storage museum:tmp mw[0].t set value "i"
execute if data storage museum:tmp {mc:"몹"} run data modify storage museum:tmp mw[0].t set value "m"
data modify storage museum:tmp ml append from storage museum:tmp mw[0]
execute if score #evnew museum.tmp matches 1 run function museum:log/ev_migrate_ev
