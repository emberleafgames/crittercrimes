@echo off
rem Fixes the top cap ending upside down in the Fence and Case clips: re-renders only the frames after the second
rem cap pops (the old frames were moved to frames3\Archive and frames\Archive). About 8 minutes.
cd /d "%~dp0"
:wait
tasklist /FI "IMAGENAME eq blender.exe" | find /I "blender.exe" >nul && (echo Waiting for the running Blender render to finish... & timeout /t 20 /nobreak >nul & goto wait)
set BL="C:\Program Files\Blender Foundation\Blender 3.4\blender.exe"
set ROOT=E:\Ember Leaf Games\Critter Crimes\advertising\Kickstarter\Asset Spread
echo start %date% %time% > capspin.log
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Fence Tick.py" -- --root "%ROOT%" --out "%~dp0out\fence" --render --samples 24 --frames frames3 >> capspin.log 2>&1
echo fence end %date% %time% >> capspin.log
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Case Deal.py" -- --root "%ROOT%" --out "%~dp0out\case" --render --samples 24 --frames frames >> capspin.log 2>&1
echo end %date% %time% >> capspin.log
