# Apply slide transitions, embedded WAV sound effects, and staggered entrance animations via PowerPoint COM
param(
    [string]$PptPath = "C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\PhishGuard_AI_7th_Sem_CSE_Project_SSU_Ready.pptx",
    [string]$PreviewDir = "C:\Users\DEVAJYOTI\.gemini\antigravity\scratch\ssu-7th-sem-project-ppt\preview_slides"
)

$ErrorActionPreference = "Stop"

# Verified constants from C:\Program Files\Microsoft Office\root\Office16\MSPPT.OLB
$ppEffectFadeSmoothly      = 3849
$ppEffectPushLeft          = 3853
$ppEffectRevealSmoothLeft  = 3894

$msoAnimEffectFly          = 2
$msoAnimEffectFade         = 10
$msoAnimEffectWipe         = 22
$msoAnimEffectRiseUp       = 34
$msoAnimEffectFadedZoom    = 48

$msoAnimTriggerWithPrev    = 2
$msoAnimTriggerAfterPrev   = 3

$msoAnimDirectionNone      = 0
$msoAnimDirectionRight     = 2
$msoAnimDirectionLeft      = 4

$sectionStarts = @(3, 6, 8, 11, 13, 16, 18, 20)

$soundsDir = Join-Path (Split-Path $PptPath -Parent) "assets\sounds"
$sndOpen   = Join-Path $soundsDir "open_chime.wav"
$sndWhoosh = Join-Path $soundsDir "soft_whoosh.wav"
$sndTick   = Join-Path $soundsDir "soft_tick.wav"
$sndPop    = Join-Path $soundsDir "soft_pop.wav"
$sndFinale = Join-Path $soundsDir "finale_chime.wav"

New-Item -ItemType Directory -Force -Path $PreviewDir | Out-Null

$hadPpt = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$ppt = $null
$pres = $null
try {
    $ppt = New-Object -ComObject PowerPoint.Application
    $withWin = if ($hadPpt) { -1 } else { 0 }
    $pres = $ppt.Presentations.Open($PptPath, 0, 0, $withWin)

    $totalEffects = 0
    $totalSounds = 0

    for ($sIdx = 1; $sIdx -le $pres.Slides.Count; $sIdx++) {
        $slide = $pres.Slides.Item($sIdx)

        # 1. Configure Slide Transition & Transition Sound
        $tr = $slide.SlideShowTransition
        $tr.AdvanceOnClick = -1   # msoTrue
        $tr.AdvanceOnTime = 0     # msoFalse
        if ($sIdx -eq 1) {
            $tr.EntryEffect = $ppEffectFadeSmoothly
            $tr.Duration = 0.70
            $tr.SoundEffect.ImportFromFile($sndOpen)
            $totalSounds++
        } elseif ($sIdx -eq $pres.Slides.Count) {
            $tr.EntryEffect = $ppEffectFadeSmoothly
            $tr.Duration = 0.85
            $tr.SoundEffect.ImportFromFile($sndFinale)
            $totalSounds++
        } elseif ($sIdx -eq 2) {
            $tr.EntryEffect = $ppEffectRevealSmoothLeft
            $tr.Duration = 0.55
            $tr.SoundEffect.ImportFromFile($sndWhoosh)
            $totalSounds++
        } elseif ($sectionStarts -contains $sIdx) {
            $tr.EntryEffect = $ppEffectPushLeft
            $tr.Duration = 0.55
            $tr.SoundEffect.ImportFromFile($sndWhoosh)
            $totalSounds++
        } else {
            $tr.EntryEffect = $ppEffectFadeSmoothly
            $tr.Duration = 0.45
            $tr.SoundEffect.ImportFromFile($sndTick)
            $totalSounds++
        }

        # 2. Clear any existing MainSequence animations
        $seq = $slide.TimeLine.MainSequence
        while ($seq.Count -gt 0) {
            $seq.Item(1).Delete()
        }

        # 3. Collect tagged shapes grouped by anim|<group_num>|<style>|<shape_idx>
        $grouped = @{}
        for ($i = 1; $i -le $slide.Shapes.Count; $i++) {
            $shp = $slide.Shapes.Item($i)
            if ($shp.Name -match "^anim\|(\d+)\|([a-z]+)\|(\d+)$") {
                $gNum = [int]$matches[1]
                $style = $matches[2]
                $ord = [int]$matches[3]
                if (-not $grouped.ContainsKey($gNum)) {
                    $grouped[$gNum] = @()
                }
                $grouped[$gNum] += [PSCustomObject]@{
                    Shape = $shp
                    Style = $style
                    Order = $ord
                }
            }
        }

        # 4. Add synchronized entrance animations per group
        $sortedGroups = $grouped.Keys | Sort-Object
        foreach ($gNum in $sortedGroups) {
            $items = $grouped[$gNum] | Sort-Object Order
            $isFirstInGroup = $true
            foreach ($item in $items) {
                $effId = $msoAnimEffectFade
                $dirId = $msoAnimDirectionNone
                $dur = 0.42

                switch ($item.Style) {
                    "fade"    { $effId = $msoAnimEffectFade;      $dirId = $msoAnimDirectionNone;  $dur = 0.40 }
                    "rise"    { $effId = $msoAnimEffectRiseUp;    $dirId = $msoAnimDirectionNone;  $dur = 0.42 }
                    "zoom"    { $effId = $msoAnimEffectFadedZoom; $dirId = $msoAnimDirectionNone;  $dur = 0.48 }
                    "wipe"    { $effId = $msoAnimEffectWipe;      $dirId = $msoAnimDirectionRight; $dur = 0.45 }
                    "flyleft" { $effId = $msoAnimEffectFly;       $dirId = $msoAnimDirectionLeft;  $dur = 0.45 }
                }

                $trig = if ($isFirstInGroup) { $msoAnimTriggerAfterPrev } else { $msoAnimTriggerWithPrev }
                $eff = $seq.AddEffect($item.Shape, $effId, 0, $trig)
                if ($dirId -ne $msoAnimDirectionNone) {
                    $eff.EffectParameters.Direction = $dirId
                }
                $eff.Timing.Duration = $dur
                if ($isFirstInGroup) {
                    $eff.Timing.TriggerDelayTime = if ($gNum -eq 1) { 0.05 } else { 0.10 }

                    if (($sIdx -eq 1 -and $gNum -eq 3) -or
                        ($sIdx -eq 7 -and $gNum -eq 1) -or
                        ($sIdx -eq 15 -and $gNum -eq 1) -or
                        ($sIdx -eq 16 -and $gNum -eq 1) -or
                        ($sIdx -eq 20 -and $gNum -eq 2)) {
                        $eff.EffectInformation.SoundEffect.ImportFromFile($sndPop)
                        $totalSounds++
                    }
                } else {
                    $eff.Timing.TriggerDelayTime = 0.0
                }

                $isFirstInGroup = $false
                $totalEffects++
            }
        }

        Write-Output ("Slide {0,2}: Transition={1} ({2}s), Sound={3}, Animations={4}" -f $sIdx, $tr.EntryEffect, $tr.Duration, $tr.SoundEffect.Name, $seq.Count)
    }

    $pres.Save()
    $pres.Export($PreviewDir, "PNG", 1280, 720)
    Write-Output "Saved transitions, $totalSounds sound cues, and $totalEffects entrance animations to $PptPath"
}
finally {
    if ($pres) { try { $pres.Close() } catch {} }
    if ($ppt -and (-not $hadPpt)) { try { $ppt.Quit() } catch {} }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
