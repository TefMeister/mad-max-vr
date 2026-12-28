import ctypes; u=ctypes.windll.user32; h=u.GetForegroundWindow(); p=ctypes.c_ulong(); u.GetWindowThreadProcessId(h,ctypes.byref(p))
import subprocess; print('in front:', subprocess.run(['tasklist','/FI','PID eq %d'%p.value,'/FO','CSV','/NH'],capture_output=True,text=True).stdout.split(',')[0])
