$data modify storage museum:tmp cur.when set from storage museum:log map."$(t):$(id)".s
$execute if data storage museum:log map."$(t):$(id)".dt unless data storage museum:log map."$(t):$(id)"{dt:""} run data modify storage museum:tmp cur.when set from storage museum:log map."$(t):$(id)".dt
