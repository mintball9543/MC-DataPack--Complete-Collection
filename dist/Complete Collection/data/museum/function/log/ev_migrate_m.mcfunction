execute store result storage museum:tmp ms.q int 1 run scoreboard players get #mgm museum.tmp
scoreboard players remove #mgm museum.tmp 1
data modify storage museum:tmp ms.l set string storage museum:tmp mw[0].description.contents[0].text 2
data modify storage museum:log ev.m append from storage museum:tmp ms
