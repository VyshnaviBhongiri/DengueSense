# Needs infrastructure and Spark running. Adds SYNTHETIC rows to your database.
param([int]$Count = 1000)
function Rows { [int](docker exec denguesense-postgres psql -U denguesense -d denguesense -tAc "select count(*) from dengue_events") }
$before = Rows
$timer = [Diagnostics.Stopwatch]::StartNew()
.\.venv\Scripts\python producer\src\main.py --mode stream --count $Count --rate 100000
$last = $before; $lastChange = 0.0
while ($timer.Elapsed.TotalSeconds - $lastChange -lt 30 -and $last - $before -lt $Count) {
    Start-Sleep -Seconds 2
    $now = Rows
    if ($now -ne $last) { $last = $now; $lastChange = $timer.Elapsed.TotalSeconds }
}
$added = $last - $before
"Sent $Count, stored $added in $([math]::Round($lastChange,1)) s ($([math]::Round($added / [math]::Max($lastChange,1),1)) rows/s)"
