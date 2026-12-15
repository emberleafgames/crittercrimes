@echo off
rem Burrow Build clip for the deco draft (Brian 12/15): Lucy's Leaves 3 moves from her cache into a burrow slot, the disc it
rem displaces coin-flips onto The MET, the token flips to its leaf side and her car hops 3 streets. Frames go to out\burrow\frames
rem (check stills: out\burrow\check_burrow_*.png). About 10-15 minutes.
cd /d "%~dp0"
:wait
tasklist /FI "IMAGENAME eq blender.exe" | find /I "blender.exe" >nul && (echo Waiting for the running Blender render to finish... & timeout /t 20 /nobreak >nul & goto wait)
set BL="C:\Program Files\Blender Foundation\Blender 3.4\blender.exe"
set ROOT=E:\Ember Leaf Games\Critter Crimes\advertising\Kickstarter\Asset Spread
echo start %date% %time% > burrow.log
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Burrow Build.py" -- --root "%ROOT%" --out "%~dp0out\burrow" --stills --render --samples 24 >> burrow.log 2>&1
echo end %date% %time% >> burrow.log
