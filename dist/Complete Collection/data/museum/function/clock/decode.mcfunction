$execute unless data storage museum:clk t."$(a)" run return 0
$execute unless data storage museum:clk t."$(b)" run return 0
$execute unless data storage museum:clk t."$(c)" run return 0
$execute store result score #cka museum.tmp run data get storage museum:clk t."$(a)" 10000000
$execute store result score #ckb museum.tmp run data get storage museum:clk t."$(b)" 10000
$execute store result score #ckc museum.tmp run data get storage museum:clk t."$(c)" 10
scoreboard players operation #cka museum.tmp += #ckb museum.tmp
scoreboard players operation #cka museum.tmp += #ckc museum.tmp
scoreboard players set #ckF museum.stat 1
execute if score #ckT museum.stat >= #cka museum.tmp run return 0
scoreboard players operation #ckT0 museum.stat = #cka museum.tmp
scoreboard players operation #ckC0 museum.stat = #ckC museum.tmp
scoreboard players operation #ckT museum.stat = #cka museum.tmp
