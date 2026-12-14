@echo off
rem v3 of the Explore + Harvest clips (Lucy now stays at East Hill). Frames go to out\explore\frames3 and out\harvest\frames3.
rem If Blender is still busy with the v2 render, this waits for it to finish first.
cd /d "%~dp0"
:wait
tasklist /FI "IMAGENAME eq blender.exe" | find /I "blender.exe" >nul && (echo Waiting for the running Blender render to finish... & timeout /t 20 /nobreak >nul & goto wait)
set BL="C:\Program Files\Blender Foundation\Blender 3.4\blender.exe"
set ROOT=E:\Ember Leaf Games\Critter Crimes\advertising\Kickstarter\Asset Spread
echo start %date% %time% > walk3.log
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Explore Walk.py" -- --root "%ROOT%" --out "%~dp0out" --render --samples 24 >> walk3.log 2>&1
echo end %date% %time% >> walk3.log
