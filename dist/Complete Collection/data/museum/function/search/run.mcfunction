$data modify storage museum:tmp sq set value {raw:"$(q)",out:""}
execute store result score #ql museum.tmp run data get storage museum:tmp sq.raw
scoreboard players set #qi museum.tmp 0
function museum:search/norm
data modify storage museum:tmp res set value []
execute unless data storage museum:tmp sq{out:""} run function museum:search/lookup with storage museum:tmp sq
function museum:search/show
