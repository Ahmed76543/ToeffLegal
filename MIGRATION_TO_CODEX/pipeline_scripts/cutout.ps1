param([string]$Src, [string]$Dst, [int]$Hard = 238, [int]$Soft = 212)
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System; using System.Drawing; using System.Drawing.Imaging; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class Cut {
  public static void Run(string src, string dst, int hard, int soft, int width) {
    Bitmap orig = new Bitmap(src);
    int w = width, h = orig.Height * width / orig.Width;
    Bitmap bmp = new Bitmap(w, h, PixelFormat.Format32bppArgb);
    using (Graphics g = Graphics.FromImage(bmp)) { g.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic; g.DrawImage(orig, 0, 0, w, h); }
    orig.Dispose();
    Rectangle r = new Rectangle(0, 0, w, h);
    BitmapData d = bmp.LockBits(r, ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
    int n = w * h; int[] px = new int[n]; Marshal.Copy(d.Scan0, px, 0, n);
    // lightness score: neutral and bright = background-like
    Func<int,int> L = (int c) => { int b = c & 255, gg = (c >> 8) & 255, rr = (c >> 16) & 255; int mn = Math.Min(rr, Math.Min(gg, b)), mx = Math.Max(rr, Math.Max(gg, b)); return (mx - mn) > 18 ? 0 : mn; };
    byte[] bg = new byte[n]; Queue<int> q = new Queue<int>();
    for (int x = 0; x < w; x++) { q.Enqueue(x); q.Enqueue((h - 1) * w + x); }
    for (int y = 0; y < h; y++) { q.Enqueue(y * w); q.Enqueue(y * w + w - 1); }
    while (q.Count > 0) {
      int i = q.Dequeue(); if (bg[i] != 0) continue; int l = L(px[i]); if (l < soft) continue;
      bg[i] = (byte)(l >= hard ? 2 : 1);
      int x = i % w, y = i / w;
      if (l < hard && y < h * 85 / 100) continue; // soft pixels spread only in the floor zone
      if (x > 0) q.Enqueue(i - 1); if (x < w - 1) q.Enqueue(i + 1); if (y > 0) q.Enqueue(i - w); if (y < h - 1) q.Enqueue(i + w);
    }
    // enclosed white pockets that reach the floor zone (between the wheels) are background too
    for (int s0 = h * 80 / 100 * w; s0 < n; s0++) {
      if (bg[s0] != 0 || L(px[s0]) < hard) continue;
      q.Enqueue(s0);
      while (q.Count > 0) { int i = q.Dequeue(); if (bg[i] != 0 || L(px[i]) < hard) continue; bg[i] = 2; int x = i % w, y = i / w;
        if (x > 0) q.Enqueue(i - 1); if (x < w - 1) q.Enqueue(i + 1); if (y > 0) q.Enqueue(i - w); if (y < h - 1) q.Enqueue(i + w); }
    }
    // floor zone: remaining light-grey shadow pixels become a soft dark shadow
    int softF = 130;
    for (int i = h * 85 / 100 * w; i < n; i++) { if (bg[i] == 0) { int l = L(px[i]); if (l >= softF) { int a = 255 * (hard - l) / (hard - softF); if (a < 0) a = 0; px[i] = (int)((uint)(a * 3 / 4) << 24); bg[i] = 3; } } }
    for (int i = 0; i < n; i++) {
      if (bg[i] == 2) px[i] = 0;
      else if (bg[i] == 1) { int l = L(px[i]); int a = 255 * (hard - l) / (hard - soft); if (a < 0) a = 0; if (a > 255) a = 255; px[i] = (int)((uint)(a * 3 / 4) << 24); }
    }
    Marshal.Copy(px, 0, d.Scan0, n); bmp.UnlockBits(d);
    bmp.Save(dst, ImageFormat.Png); bmp.Dispose();
  }
}
"@
Get-ChildItem $Src -Filter *.png | Where-Object { $_.Name -match '^0' } | ForEach-Object {
  $map = @{ '01'='mt07'; '03'='z900'; '04'='duke390'; '05'='adv890'; '06'='cb650r'; '07'='gs1300'; '08'='st765'; '09'='monster' }
  $pre = $_.Name.Substring(0,2)
  $name = $null
  if ($_.Name -like '02*korrigiert*') { $name = 't700' } elseif ($map.ContainsKey($pre)) { $name = $map[$pre] }
  if ($name) {
    $out = Join-Path $Dst ($name + '.png')
    [Cut]::Run($_.FullName, $out, $Hard, $Soft, 1000)
    "{0} -> {1} ({2} KB)" -f $_.Name, $name, [int]((Get-Item $out).Length/1KB)
  }
}
