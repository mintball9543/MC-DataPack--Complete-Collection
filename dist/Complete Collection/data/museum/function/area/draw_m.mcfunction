$scoreboard players set #n museum.tmp $(sx)
execute positioned ~ ~ ~ run function museum:area/ex
$scoreboard players set #n museum.tmp $(sx)
$execute positioned ~ ~$(sy) ~ run function museum:area/ex
$scoreboard players set #n museum.tmp $(sx)
$execute positioned ~ ~ ~$(sz) run function museum:area/ex
$scoreboard players set #n museum.tmp $(sx)
$execute positioned ~ ~$(sy) ~$(sz) run function museum:area/ex
$scoreboard players set #n museum.tmp $(sy)
execute positioned ~ ~ ~ run function museum:area/ey
$scoreboard players set #n museum.tmp $(sy)
$execute positioned ~$(sx) ~ ~ run function museum:area/ey
$scoreboard players set #n museum.tmp $(sy)
$execute positioned ~ ~ ~$(sz) run function museum:area/ey
$scoreboard players set #n museum.tmp $(sy)
$execute positioned ~$(sx) ~ ~$(sz) run function museum:area/ey
$scoreboard players set #n museum.tmp $(sz)
execute positioned ~ ~ ~ run function museum:area/ez
$scoreboard players set #n museum.tmp $(sz)
$execute positioned ~$(sx) ~ ~ run function museum:area/ez
$scoreboard players set #n museum.tmp $(sz)
$execute positioned ~ ~$(sy) ~ run function museum:area/ez
$scoreboard players set #n museum.tmp $(sz)
$execute positioned ~$(sx) ~$(sy) ~ run function museum:area/ez
