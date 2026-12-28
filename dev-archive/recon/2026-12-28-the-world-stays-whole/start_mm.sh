#!/usr/bin/env bash
# start_mm.sh go   = install the last build (tests must have passed) and start the game behind other windows, pad plugged in first
# start_mm.sh menu = unplug the start pad (or a test pad becomes number two), press A until the car is there
T=~/github-backups/_lanes-next-wt/plugins/lanes/tools; G="D:/SteamLibrary/steamapps/common/Mad Max"; B=~/github-backups/staging/mad-max-vr/proxy-dxgi/build
up() { tasklist //FI "IMAGENAME eq MadMax.exe" 2>/dev/null | grep -q MadMax; }
if [ "$1" = go ]; then
  grep -q "SELFTEST PASSED" "$B/last.txt" || { echo "the last build did not pass"; exit 1; }
  up && { echo "the game is still running"; exit 1; }
  cp "$B/dxgi.dll" "$G/dxgi.dll" && sha256sum "$G/dxgi.dll" | cut -c1-12; rm -f "$TEMP/mm-backstage.log"
  powershell -NoProfile -Command '$t="$env:USERPROFILE\github-backups\_lanes-next-wt\plugins\lanes\tools"; $g="D:\SteamLibrary\steamapps\common\Mad Max"; Start-Process python -ArgumentList "`"$t\backstage\backstage.py`" pad serve" -WindowStyle Hidden; Start-Sleep 2; Start-Process python -ArgumentList "`"$t\backstage\backstage.py`" launch --watch MadMax.exe --log `"$env:TEMP\mm-backstage.log`" -- `"$g\MadMax.exe`" /windowed /widthW=1280 /heightW=720 /motionblur=0" -WorkingDirectory $g -WindowStyle Hidden; $n=0; while($n -lt 20 -and -not (Get-Process MadMax -EA SilentlyContinue)){Start-Sleep 1;$n++}; (Get-Process MadMax -EA SilentlyContinue).Id'
else
  # The title's picture changes from start to start, so nothing is compared: A on the title, A on RESUME GAME (it stands first), harmless while loading.
  L="$G/madmax_vr_proxy_log.txt"; N=$(stat -c %s "$L")
  python $T/backstage/backstage.py pad send quit >/dev/null 2>&1
  for i in $(seq 1 60); do up || { echo "game gone"; break; }; tail -c 30000 "$L" | grep -a "car at -\?[0-9]" | tail -1 | cut -c1-120 | grep . && break; python "$(dirname "$0")/padbtn.py" a 0.3 >/dev/null 2>&1; sleep 3; done
fi
date +%T
