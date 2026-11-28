scoreboard players operation #v museum.tmp = @s museum
scoreboard players set @s museum 0
execute if score #v museum.tmp matches 1 run return run function museum:ui/menu
execute if score #v museum.tmp matches 2 run return run function museum:ui/detail_menu
execute if score #v museum.tmp matches 9000 run return run function museum:ui/settings
execute if score #v museum.tmp matches 8 run return run function museum:ui/search
execute if score #v museum.tmp matches 10000000..13999999 run return run function museum:cho/open
execute if score #v museum.tmp matches 3 run return run function museum:ui/playtime
execute if score #v museum.tmp matches 5001..5999 run return run function museum:ui/log_page
execute if score #v museum.tmp matches 9 run return run dialog clear @s
execute if score #v museum.tmp matches 1001..1999 run return run function museum:ui/adv_page
execute if score #v museum.tmp matches 2001..2999 run return run function museum:ui/item_page
execute if score #v museum.tmp matches 3001..3999 run return run function museum:ui/mob_page
execute if score #v museum.tmp matches 4001..4999 run return run function museum:ui/detail
function museum:ui/menu
