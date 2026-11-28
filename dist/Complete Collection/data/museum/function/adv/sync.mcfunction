function museum:gen/adv_sync
execute store result score #ann museum.tmp run gamerule show_advancement_messages
gamerule show_advancement_messages false
function museum:gen/adv_sync_criteria
execute if score #ann museum.tmp matches 1 run gamerule show_advancement_messages true
