execute unless data storage museum:tmp mw[0] run return 0
execute if data storage museum:tmp mw[0].type run function museum:log/ev_migrate_one
data remove storage museum:tmp mw[0]
function museum:log/ev_migrate_step
