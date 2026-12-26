execute store success score #evnew museum.tmp unless score #qi museum.stat matches 0..
execute if score #evnew museum.tmp matches 1 run function museum:log/ev_reset
data modify storage museum:tmp ml set value []
data modify storage museum:tmp mw set value []
data modify storage museum:tmp mw set from storage museum:log list
function museum:log/ev_migrate_step
data modify storage museum:log list set from storage museum:tmp ml
data remove storage museum:tmp mw
data remove storage museum:tmp ml
scoreboard players set #logv museum.stat 2
