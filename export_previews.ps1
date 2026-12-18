param(
    [string]$PptPath = "C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\PhishGuard_AI_7th_Sem_CSE_Project_SSU_v2.pptx",
    [string]$PreviewDir = "C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\preview_slides"
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $PreviewDir | Out-Null

$ppEffectFadeSmoothly = 3849
$ppEffectPushLeft     = 3853
$sectionStarts        = @(3, 6, 9, 11, 14, 17)

$ppt = $null
$pres = $null
try {
    $ppt = New-Object -ComObject PowerPoint.Application
    $pres = $ppt.Presentations.Open($PptPath, $false, $false, $false)

    for ($sIdx = 1; $sIdx -le $pres.Slides.Count; $sIdx++) {
        $slide = $pres.Slides.Item($sIdx)
        $tr = $slide.SlideShowTransition
        $tr.AdvanceOnClick = -1
        $tr.AdvanceOnTime = 0
        if ($sectionStarts -contains $sIdx) {
            $tr.EntryEffect = $ppEffectPushLeft
            $tr.Duration = 0.50
        } else {
            $tr.EntryEffect = $ppEffectFadeSmoothly
            $tr.Duration = 0.45
        }
    }

    $pres.Save()
    $pres.Export($PreviewDir, "PNG", 1280, 720)
    Write-Host "Applied transitions and exported $($pres.Slides.Count) slide previews to $PreviewDir"
}
finally {
    if ($pres -ne $null) { try { $pres.Close() } catch {} }
    if ($ppt -ne $null) { try { $ppt.Quit() } catch {} }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
