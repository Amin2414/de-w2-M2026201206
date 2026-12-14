# capture_shots.ps1 — ekran görüntülərini real terminal pəncərəsindən avtomatik çəkir.
#
# Hər görüntüdə whoami, tarix və ID görünür. Pəncərələr açılır, əmr icra olunur,
# pəncərə şəklə çəkilir və bağlanır.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\capture_shots.ps1

param(
    [string]$Root = (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)),
    [string]$Filter = ""
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public class Win32Cap {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  public static IntPtr ByTitle(string part) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      StringBuilder sb = new StringBuilder(512);
      GetWindowText(h, sb, 512);
      if (sb.ToString().Contains(part)) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
}
'@
[Win32Cap]::SetProcessDPIAware() | Out-Null

$shots = @(
    @{ name = "01_whoami_date_id";   wait = 4;  desc = "Sübut: whoami + tarix + tələbə ID";
       body = "Write-Host ''; Write-Host 'Sifariş və müştəri datasi: 61 562 / 2 227 sətir'; Write-Host 'Qovluq:'; Get-Location" }
    @{ name = "02_profile_shape_info"; wait = 9; desc = "1. Tanıma - shape, info(), isna().sum()";
       body = "python scripts\01_profile.py | Select-Object -First 23" }
    @{ name = "03_value_counts";     wait = 8;  desc = "1. Tanıma - value_counts(): status və city";
       body = "python scripts\proof_output.py value_counts" }
    @{ name = "04_hidden_na";        wait = 7;  desc = "Gizli boşluq: N/A mətni NaN kimi gizlədilib";
       body = "python scripts\proof_output.py hidden_na" }
    @{ name = "05_cleaning_log";     wait = 11; desc = "2. Təmizləmə jurnalı - 61 562 -> 60 618";
       body = "python scripts\02_clean.py | Select-Object -Last 20" }
    @{ name = "06_cleaning_log_csv"; wait = 5;  desc = "cleaning_log.csv faylı (14 addım)";
       body = "Import-Csv cleaning_log.csv -Encoding UTF8 | Format-Table -AutoSize" }
    @{ name = "07_merge_indicator";  wait = 11; desc = "3. Birləşdirmə - validate + indicator + dublikat təsiri";
       body = "python scripts\03_merge.py" }
    @{ name = "08_pivot";            wait = 9;  desc = "4(a) Şəhər x ay gəlir pivotu";
       body = "python scripts\proof_output.py pivot" }
    @{ name = "09_median_days";      wait = 9;  desc = "4(b) 1-ci və 2-ci sifariş arası günlərin medianası";
       body = "python scripts\proof_output.py median" }
    @{ name = "10_polars_benchmark"; wait = 16; desc = "5. pandas vs Polars lazy - 3 ölçmənin ortası";
       body = "python scripts\05_polars.py" }
    @{ name = "11_explain";          wait = 5;  desc = "5. lf.explain(optimized=True) - pushdown";
       body = "`$i=(Select-String -Path reports\polars_plan.txt -Pattern 'optimized=True').LineNumber; Get-Content reports\polars_plan.txt -Encoding UTF8 | Select-Object -Skip `$i -First 26 | ForEach-Object { if (`$_.Length -gt 112) { `$_.Substring(0,112) } else { `$_ } }" }
    @{ name = "12_git_log";          wait = 5;  desc = "Git prosesi - commit tarixçəsi";
       body = "git log --oneline; Write-Host ''; git status --short; Write-Host '(boş = hər şey commit olunub)'" }
)

$outDir = Join-Path $Root "screenshots"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$tmpDir = Join-Path $env:TEMP "de-w2-shots"
New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null

$utf8Bom = New-Object System.Text.UTF8Encoding($true)
$results = @()

foreach ($shot in $shots) {
    if ($Filter -and -not $shot.name.Contains($Filter)) { continue }
    $title = "de-w2-M2026201206 :: $($shot.name)"
    $script = @"
`$Host.UI.RawUI.WindowTitle = '$title'
chcp 65001 > `$null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Clear-Host
Write-Host ('whoami : ' + (whoami))
Write-Host ('date   : ' + (Get-Date -Format 'dd.MM.yyyy HH:mm:ss') + '    ID: M2026201206    qrup: M656a2')
Write-Host ('mövzu  : $($shot.desc)')
Write-Host ('-' * 100)
$($shot.body)
Write-Host ''
Write-Host ('[ ' + (whoami) + '  |  ' + (Get-Date -Format 'dd.MM.yyyy HH:mm') + '  |  M2026201206 ]')
Write-Host '[ bitdi ]'
"@
    $tmp = Join-Path $tmpDir "$($shot.name).ps1"
    [System.IO.File]::WriteAllText($tmp, $script, $utf8Bom)

    $p = Start-Process powershell -ArgumentList @('-NoExit', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $tmp) `
        -WorkingDirectory $Root -PassThru
    Start-Sleep -Seconds $shot.wait

    $h = [IntPtr]::Zero
    for ($i = 0; $i -lt 24; $i++) {
        $h = [Win32Cap]::ByTitle($shot.name)
        if ($h -ne [IntPtr]::Zero) { break }
        Start-Sleep -Milliseconds 400
    }
    if ($h -eq [IntPtr]::Zero) { $p.Refresh(); $h = $p.MainWindowHandle }
    if ($h -eq [IntPtr]::Zero) {
        Write-Host "  XƏTA: pəncərə tapılmadı ($($shot.name))"
        Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
        continue
    }
    [Win32Cap]::ShowWindow($h, 9) | Out-Null
    [Win32Cap]::SetForegroundWindow($h) | Out-Null
    Start-Sleep -Milliseconds 950

    $r = New-Object Win32Cap+RECT
    [Win32Cap]::GetWindowRect($h, [ref]$r) | Out-Null
    $inset = 12
    $x = $r.Left + $inset; $y = $r.Top + $inset
    $w = ($r.Right - $r.Left) - 2 * $inset; $hh = ($r.Bottom - $r.Top) - 2 * $inset
    $file = Join-Path $outDir "$($shot.name).png"

    $bmp = New-Object System.Drawing.Bitmap($w, $hh)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($x, $y, 0, 0, $bmp.Size)
    $bmp.Save($file, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue

    $kb = [math]::Round((Get-Item $file).Length / 1kb)
    Write-Host ("  OK  {0,-26} {1,4} KB  {2}x{3}" -f $shot.name, $kb, $w, $hh)
    $results += [pscustomobject]@{ fayl = "$($shot.name).png"; olcu = "${w}x${hh}"; kb = $kb }
}

Write-Host ""
Write-Host "Hazır: $($results.Count) / $($shots.Count) görüntü -> $outDir"
