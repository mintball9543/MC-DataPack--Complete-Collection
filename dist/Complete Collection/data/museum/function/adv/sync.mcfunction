execute unless data storage museum:data team.a run data modify storage museum:data team.a set value {}
execute unless data storage museum:data team.c run data modify storage museum:data team.c set value {}
function museum:gen/team_collect
function museum:gen/team_give
execute as @a[scores={museum.got=2..},tag=!museum.joined] run tellraw @s [{"text":"[박물관] ","color":"gold"},{"text":"공유된 발전과제 ","color":"gray"},{"score":{"name":"@s","objective":"museum.got"},"color":"yellow"},{"text":"개를 받았습니다.","color":"gray"}]
