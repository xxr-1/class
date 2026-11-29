$ErrorActionPreference='Stop'
Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class TaskWordWindows {
 public delegate bool Callback(IntPtr hwnd,IntPtr p);
 [DllImport("user32.dll")] public static extern bool EnumWindows(Callback c,IntPtr p);
 [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr h,Callback c,IntPtr p);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
 public static void Show(int pid){ EnumWindows((h,p)=>{uint id;GetWindowThreadProcessId(h,out id);if(id==pid){var s=new StringBuilder(512);GetWindowText(h,s,512);Console.WriteLine("Window "+h+" "+s);EnumChildWindows(h,(ch,cp)=>{var t=new StringBuilder(512);GetWindowText(ch,t,512);if(t.Length>0) Console.WriteLine("  "+t);return true;},IntPtr.Zero);}return true;},IntPtr.Zero); }
}
'@
Get-Process WINWORD -ErrorAction SilentlyContinue | Where-Object { $_.StartTime -gt [datetime]'2026-09-06T09:22:00' } | ForEach-Object { Write-Output "PID $($_.Id) CPU $($_.CPU)"; [TaskWordWindows]::Show($_.Id) }
