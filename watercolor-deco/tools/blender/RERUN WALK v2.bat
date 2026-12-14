@echo off
rem v2 of the Explore + Harvest clips and the Fence clip. Frames go to out\explore\frames2, out\harvest\frames2, out\fence\frames2.
cd /d "%~dp0"
tasklist /FI "IMAGENAME eq blender.exe" | find /I "blender.exe" >nul && (echo Blender is already running. Wait for it to finish, then run this again. & pause & exit /b)
set BL="C:\Program Files\Blender Foundation\Blender 3.4\blender.exe"
set ROOT=E:\Ember Leaf Games\Critter Crimes\advertising\Kickstarter\Asset Spread
echo start %date% %time% > walk2.log
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Fence Tick.py" -- --root "%ROOT%" --out "%~dp0out\fence" --render --samples 24 >> walk2.log 2>&1
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Explore Walk.py" -- --root "%ROOT%" --out "%~dp0out" --render --samples 24 >> walk2.log 2>&1
echo end %date% %time% >> walk2.log
