$data modify storage museum:tmp sq.c set string storage museum:tmp sq.raw $(i) $(j)
execute if data storage museum:tmp sq{c:" "} run return 0
data modify storage museum:tmp sq.lc set from storage museum:tmp sq.c
function museum:search/norm_lower with storage museum:tmp sq
function museum:search/norm_cat with storage museum:tmp sq
