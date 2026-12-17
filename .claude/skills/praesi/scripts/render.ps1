# Export slides of a .pptx as PNG through PowerPoint (no LibreOffice on these machines).
#   powershell -NoProfile -ExecutionPolicy Bypass -File render.ps1 -Deck <deck.pptx> -Out <folder> [-Slides "3,5,6"]
# Opening the file in PowerPoint is also the real validity check: a deck PowerPoint would "repair" fails here.
# -Slides is a comma-separated string on purpose: with -File, PowerShell would glue an [int[]] "3,5,6" into 356.
param([Parameter(Mandatory=$true)][string]$Deck, [Parameter(Mandatory=$true)][string]$Out, [string]$Slides = "")
$Deck = (Resolve-Path $Deck).Path
New-Item -ItemType Directory -Force $Out | Out-Null
$Out = (Resolve-Path $Out).Path
$ppt = New-Object -ComObject PowerPoint.Application
$p = $null
try {
  # ReadOnly, Untitled=false, WithWindow=false
  $p = $ppt.Presentations.Open($Deck, $true, $false, $false)
  $n = $p.Slides.Count
  $list = if ($Slides.Trim()) { $Slides -split '[,; ]+' | Where-Object { $_ } | ForEach-Object { [int]$_ } } else { 1..$n }
  foreach ($i in $list) {
    if ($i -lt 1 -or $i -gt $n) { Write-Warning "slide $i does not exist (deck has $n)"; continue }
    $f = Join-Path $Out ("slide{0:D2}.png" -f $i)
    $p.Slides.Item($i).Export($f, "PNG", 1600, 900)
    $f
  }
} finally {
  if ($p) { $p.Close() }
  # Other decks may be open (user, parallel runs): only quit an otherwise empty PowerPoint.
  if ($ppt.Presentations.Count -eq 0) { $ppt.Quit() }
}
