@echo off
rem v5 of the Explore and Harvest clips (Brian 12/15): Tommy walks North Meadow -> East Hill instead of Lucy.
rem Frames go to out\explore\frames5 and out\harvest\frames5 (check stills: out\check_*.png). About 20-25 minutes.
cd /d "%~dp0"
:wait
tasklist /FI "IMAGENAME eq blender.exe" | find /I "blender.exe" >nul && (echo Waiting for the running Blender render to finish... & timeout /t 20 /nobreak >nul & goto wait)
set BL="C:\Program Files\Blender Foundation\Blender 3.4\blender.exe"
set ROOT=E:\Ember Leaf Games\Critter Crimes\advertising\Kickstarter\Asset Spread
echo start %date% %time% > walk5.log
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Explore Walk.py" -- --root "%ROOT%" --out "%~dp0out" --stills --render --samples 24 --frames frames5 --walker tommy >> walk5.log 2>&1
echo end %date% %time% >> walk5.log
