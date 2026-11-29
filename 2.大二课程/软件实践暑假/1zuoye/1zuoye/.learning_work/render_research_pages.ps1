# Use the Word page image API to inspect actual pagination without PDF export.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$taskInput=Join-Path ([System.IO.Path]::GetTempPath()) 'carbon_research_revision/report.docx'
$taskRender=Join-Path $PSScriptRoot 'research_revision/render'
New-Item -ItemType Directory -Path $taskRender -Force | Out-Null
$taskWord=$null
$taskDoc=$null
try {
    $taskWord=New-Object -ComObject Word.Application
    $taskWord.Visible=$false
    $taskWord.DisplayAlerts=0
    $taskDoc=$taskWord.Documents.Open($taskInput,$false,$true)
    $taskDoc.ActiveWindow.View.Type=3
    $taskDoc.Repaginate()
    $taskPages=$taskDoc.ActiveWindow.Panes.Item(1).Pages
    Write-Output "Pages: $($taskPages.Count)"
    for ($taskPageIndex=1;$taskPageIndex -le $taskPages.Count;$taskPageIndex++) {
        $taskBytes=[byte[]]$taskPages.Item($taskPageIndex).EnhMetaFileBits
        $taskStream=New-Object System.IO.MemoryStream(,$taskBytes)
        $taskMeta=New-Object System.Drawing.Imaging.Metafile($taskStream)
        $taskBitmap=New-Object System.Drawing.Bitmap(1240,1754)
        $taskGraphics=[System.Drawing.Graphics]::FromImage($taskBitmap)
        $taskGraphics.Clear([System.Drawing.Color]::White)
        $taskGraphics.DrawImage($taskMeta,0,0,1240,1754)
        $taskBitmap.Save((Join-Path $taskRender "page-$taskPageIndex.png"),[System.Drawing.Imaging.ImageFormat]::Png)
        $taskGraphics.Dispose()
        $taskBitmap.Dispose()
        $taskMeta.Dispose()
        $taskStream.Dispose()
        Write-Output "Rendered page $taskPageIndex"
    }
} finally {
    if ($null -ne $taskDoc) { $taskDoc.Close(0); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($taskDoc) }
    if ($null -ne $taskWord) { $taskWord.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($taskWord) }
}

