# Start a command outside the caller's job object (CREATE_BREAKAWAY_FROM_JOB), so long lab chains survive the Claude
# session teardown (which kills its job, orphans included; WMI launches die to the WMI job quota). User 11-03
# "Yes, detach it". Prints the new PID. Stop a detached chain with: taskkill /T /F /PID <pid>
#   powershell.exe -NoProfile -File lab/r2_tools/detach.ps1 "powershell.exe -NoProfile -ExecutionPolicy Bypass -File D:\ai-combat-sdk2\lab\r2_tools\chain144.ps1"
param([Parameter(Mandatory)][string]$Cmd, [string]$Cwd = "D:\ai-combat-sdk2")
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public static class Detach {
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    struct SI { public int cb; public string r, d, t; public int x, y, xs, ys, xc, yc, fa, fl; public short sw, cb2; public IntPtr r2, i, o, e; }
    [StructLayout(LayoutKind.Sequential)] struct PI { public IntPtr hp, ht; public int pid, tid; }
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern bool CreateProcessW(string app, string cmd, IntPtr pa, IntPtr ta, bool inherit, uint flags, IntPtr env,
                                      string cwd, ref SI si, out PI pi);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
    public static int Run(string cmd, string cwd) {
        var si = new SI(); si.cb = Marshal.SizeOf(si); PI pi;
        // BREAKAWAY_FROM_JOB | CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
        if (!CreateProcessW(null, cmd, IntPtr.Zero, IntPtr.Zero, false, 0x01000000 | 0x08000000 | 0x00000200,
                            IntPtr.Zero, cwd, ref si, out pi)) return -Marshal.GetLastWin32Error();
        CloseHandle(pi.hp); CloseHandle(pi.ht); return pi.pid;
    }
}
'@
$p = [Detach]::Run($Cmd, $Cwd)
if ($p -lt 0) { Write-Error "CreateProcess failed, Win32 error $(-$p) (5 = job forbids breakaway)"; exit 1 }
$p
