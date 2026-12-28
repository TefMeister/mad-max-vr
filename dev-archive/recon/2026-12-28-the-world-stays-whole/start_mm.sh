#!/usr/bin/env bash
# start_mm.sh go   = install the last build (tests must have passed) and start the game behind other windows, pad plugged in first
# start_mm.sh menu = menus by pad, unplug that pad (or a test pad becomes number two), end when the car or Max is there
T=~/github-backups/_lanes-next-wt/plugins/lanes/tools; G="D:/SteamLibrary/steamapps/common/Mad Max"; B=~/github-backups/staging/mad-max-vr/proxy-dxgi/build
up() { tasklist //FI "IMAGENAME eq MadMax.exe" 2>/dev/null | grep -q MadMax; }
if [ "$1" = go ]; then
  grep -q "SELFTEST PASSED" "$B/last.txt" || { echo "the last build did not pass"; exit 1; }
  up && { echo "the game is still running"; exit 1; }
  cp "$B/dxgi.dll" "$G/dxgi.dll" && sha256sum "$G/dxgi.dll" | cut -c1-12; rm -f "$TEMP/mm-backstage.log"
  powershell -NoProfile -Command '$t="$env:USERPROFILE\github-backups\_lanes-next-wt\plugins\lanes\tools"; $g="D:\SteamLibrary\steamapps\common\Mad Max"; Start-Process python -ArgumentList "`"$t\backstage\backstage.py`" pad serve" -WindowStyle Hidden; Start-Sleep 2; Start-Process python -ArgumentList "`"$t\backstage\backstage.py`" launch --watch MadMax.exe --log `"$env:TEMP\mm-backstage.log`" -- `"$g\MadMax.exe`" /windowed /widthW=1280 /heightW=720 /motionblur=0" -WorkingDirectory $g -WindowStyle Hidden; $n=0; while($n -lt 20 -and -not (Get-Process MadMax -EA SilentlyContinue)){Start-Sleep 1;$n++}; (Get-Process MadMax -EA SilentlyContinue).Id'
else
  cd ~/github-backups/ai-game-control-profiles/routes/mad-max && python $T/menu-o-matic/menu_o_matic.py run title-to-seated-by-pad.json --exe MadMax.exe --timeout 180 2>&1 | tail -1 | cut -c1-200
  python $T/backstage/backstage.py pad send quit >/dev/null 2>&1
  L="$G/madmax_vr_proxy_log.txt"
  for i in $(seq 1 150); do tail -c 30000 "$L" | grep -a "car steer:\|sideways steer:" | tail -1 | cut -c1-200 | grep . && break; sleep 1; up || { echo "game gone"; break; }; done
fi
date +%T
