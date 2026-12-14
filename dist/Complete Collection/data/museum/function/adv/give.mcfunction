execute store result score #ann museum.tmp run gamerule show_advancement_messages
gamerule show_advancement_messages false
$advancement grant @s only $(id)
execute if score #ann museum.tmp matches 1 run gamerule show_advancement_messages true
scoreboard players add @s museum.got 1
