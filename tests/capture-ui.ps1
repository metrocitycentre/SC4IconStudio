# Run on Windows 11 with an interactive desktop after building the executable.
param(
  [string]$Exe = (Join-Path $PSScriptRoot '..\app\SC4 Icon Studio.exe'),
  [string]$Output = (Join-Path $PSScriptRoot '..\ui-screenshots')
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class UiNative {
 public delegate bool EnumProc(IntPtr h, IntPtr p);
 [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr p);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
 [DllImport("user32.dll", EntryPoint="SendMessageW", CharSet=CharSet.Unicode)] public static extern IntPtr SendText(IntPtr h, uint m, IntPtr w, string s);
 [DllImport("user32.dll")] public static extern IntPtr GetDlgItem(IntPtr h, int id);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
 [StructLayout(LayoutKind.Sequential)] public struct RECT {public int l,t,r,b;}
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 public static IntPtr Find(uint pid, string title) {
  IntPtr found=IntPtr.Zero;
  EnumWindows(delegate(IntPtr h, IntPtr p) {
   uint owner; GetWindowThreadProcessId(h,out owner);
   var s=new StringBuilder(512);GetWindowText(h,s,512);
   if(owner==pid && s.ToString()==title){found=h;return false;}return true;
  },IntPtr.Zero); return found;
 }
}
'@
New-Item -ItemType Directory -Force $Output | Out-Null
$proc = Start-Process -FilePath (Resolve-Path $Exe) -ArgumentList '--ui-capture' -PassThru
function Wait-Window([string]$Title) {
 for ($i=0;$i -lt 100;$i++) {
  Start-Sleep -Milliseconds 100
  $h=[UiNative]::Find([uint32]$proc.Id,$Title)
  if ($h -ne [IntPtr]::Zero) {return $h}
  if ($proc.HasExited) {throw "Application exited with $($proc.ExitCode)"}
 }
 throw "Window not found: $Title"
}
function Shot([IntPtr]$H,[string]$Name) {
 Start-Sleep -Milliseconds 350
 $r=New-Object UiNative+RECT
 if (![UiNative]::GetWindowRect($H,[ref]$r)) {throw 'GetWindowRect failed'}
 $bmp=New-Object Drawing.Bitmap ($r.r-$r.l),($r.b-$r.t)
 $g=[Drawing.Graphics]::FromImage($bmp)
 $dc=$g.GetHdc()
 try {if (![UiNative]::PrintWindow($H,$dc,2)) {throw 'PrintWindow failed'}} finally {$g.ReleaseHdc($dc);$g.Dispose()}
 $bmp.Save((Join-Path (Resolve-Path $Output) "$Name.png"),[Drawing.Imaging.ImageFormat]::Png);$bmp.Dispose()
}
function Command([IntPtr]$H,[int]$Id) {
 [void][UiNative]::SendMessage($H,0x111,[IntPtr]$Id,[IntPtr]::Zero)
}
try {
 $main=Wait-Window 'SC4 Icon Studio'
 [void][UiNative]::SendMessage([UiNative]::GetDlgItem($main,112),0xf5,[IntPtr]::Zero,[IntPtr]::Zero)
 Command $main 400
 Shot $main '01-choose'
 Command $main 121
 Shot $main '02-import'
 Command $main 122
 Shot $main '03-generate'
 Command $main 201
 $d=Wait-Window 'Settings';Shot $d '04-settings';Command $d 307
 Command $main 203
 $d=Wait-Window 'About SC4 Icon Studio';Shot $d '05-about';Command $d 308
 Command $main 206
 $d=Wait-Window 'Report a Problem';Shot $d '06-issue-details'
 foreach ($pair in @(@(501,'Test icon issue'),@(502,'Preview does not match the selection.'),@(506,'test@example.com'))) {
  [void][UiNative]::SendText([UiNative]::GetDlgItem($d,$pair[0]),0x0c,[IntPtr]::Zero,$pair[1])
 }
 Command $d 511;Shot $d '07-system-logs'
 Command $d 511;Shot $d '08-review'
 Command $d 510;Command $d 510
} finally {
 if (!$proc.HasExited) {[void][UiNative]::SendMessage($main,0x10,[IntPtr]::Zero,[IntPtr]::Zero);if (!$proc.WaitForExit(5000)) {$proc.Kill()}}
}
