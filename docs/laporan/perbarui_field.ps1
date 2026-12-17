# Perbarui daftar isi, daftar tabel/gambar, nomor caption, dan rujukan silang lewat Word, lalu ekspor PDF.
# Contoh: pwsh -File perbarui_field.ps1 -In <path docx absolut> -Out <path pdf absolut> -UpdateFields
param([string]$In, [string]$Out, [switch]$UpdateFields)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($In, $false, $false)
  if ($UpdateFields) {
    foreach ($t in $doc.TablesOfContents) { [void]$t.Update() }
    foreach ($t in $doc.TablesOfFigures) { [void]$t.Update() }
    [void]$doc.Fields.Update()
    foreach ($t in $doc.TablesOfContents) { [void]$t.UpdatePageNumbers() }
    foreach ($t in $doc.TablesOfFigures) { [void]$t.UpdatePageNumbers() }
    $doc.Save()
  }
  if ($Out) { $doc.ExportAsFixedFormat($Out, 17) }
  $doc.Close($false)
} finally { $word.Quit() }
