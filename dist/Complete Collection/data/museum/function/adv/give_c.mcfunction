$execute if entity @s[advancements={$(id)=true}] run return 0
execute store result score #ann museum.tmp run gamerule show_advancement_messages
gamerule show_advancement_messages false
$advancement grant @s only $(id) $(c)
execute if score #ann museum.tmp matches 1 run gamerule show_advancement_messages true
$execute if entity @s[advancements={$(id)=true}] run function museum:adv/gave {k:"$(k)"}
