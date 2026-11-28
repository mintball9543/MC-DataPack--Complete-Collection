data modify storage museum:log started set value 1b
data modify storage museum:log pre set value 1b
function museum:gen/log_backfill
data remove storage museum:log pre
