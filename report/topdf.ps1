param([string]$src = "C:\Users\M RIZKY\Documents\Benchmark_Heart_Disease\report\Benchmark_Diagnostik_Model_Prediktif_Muhammad_Rizky_231250000522")
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$d = $w.Documents.Open($src + ".docx")
$n = 0
foreach ($p in @($d.Paragraphs)) {
  $t = $p.Range.Text
  if ($t.StartsWith("[[EQ]]")) {
    $r = $p.Range
    $r.MoveEnd(1, -1) | Out-Null
    $f = $d.Range($r.Start, $r.Start + 6)
    $f.Delete() | Out-Null
    $r = $p.Range
    $r.MoveEnd(1, -1) | Out-Null
    $om = $d.OMaths.Add($r)
    $om.OMaths(1).BuildUp()
    $n++
  }
}
Write-Output ("equations: " + $n)
$d.Fields.Update() | Out-Null
$d.Save()
$d.SaveAs([ref]($src + ".pdf"), [ref]17)
Write-Output ("pages: " + $d.ComputeStatistics(2))
$d.Close([ref]0)
$w.Quit()
