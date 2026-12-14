tag @s add museum.natural
$execute unless data storage museum:data confirmed."$(id)" if data storage museum:data found."$(id)" run function museum:items/unrecord {id:"$(id)"}
