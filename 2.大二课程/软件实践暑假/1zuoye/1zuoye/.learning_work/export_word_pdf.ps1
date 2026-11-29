# 使用独立的隐藏 Word 实例导出学习指南，不修改原文件。
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
$taskDocx = Join-Path ([System.IO.Path]::GetTempPath()) 'carbon_learning_doc_qa/guide.docx'
$taskPdf = Join-Path ([System.IO.Path]::GetTempPath()) 'carbon_learning_doc_qa/guide.pdf'
$taskWord = $null
$taskDocument = $null
try {
    $taskWord = New-Object -ComObject Word.Application
    $taskWord.Visible = $false
    $taskWord.DisplayAlerts = 0
    Write-Output "Opening guide"
    $taskDocument = $taskWord.Documents.Open($taskDocx, $false, $true)
    Write-Output "Opened guide"
    $taskDocument.Repaginate()
    Write-Output "Repaginated guide: $($taskDocument.ComputeStatistics(2)) pages"
    $taskDocument.ExportAsFixedFormat($taskPdf, 17, $false, 1, 0, 1, 1, 0, $false, $false, 0, $false, $true, $false)
    Copy-Item -LiteralPath $taskPdf -Destination (Join-Path $PSScriptRoot 'guide_qa.pdf')
    Write-Output "PDF exported: $taskPdf"
    Write-Output "Pages: $($taskDocument.ComputeStatistics(2))"
} finally {
    if ($null -ne $taskDocument) {
        $taskDocument.Close(0)
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($taskDocument)
    }
    if ($null -ne $taskWord) {
        $taskWord.Quit()
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($taskWord)
    }
}
