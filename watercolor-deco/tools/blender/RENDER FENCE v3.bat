@echo off
rem Fence clip v3 (Brian's 12/14 comment): street along the bottom, Vixcent's car hops E 23rd -> 25th,
rem two Flame Capos pop out of her Fence icon as 3D metal bottlecaps and stack.
rem Step 1 builds the 3D bottlecap assets: Asset Spread\Tokens\Capo <Owl/Turtle/Flame/Feather> 3D.blend
rem Step 2 renders the clip to out\fence\frames3 (check stills first: out\fence\check3_fence_*.png).
rem If Blender is still busy with another render, this waits for it to finish first.
cd /d "%~dp0"
:wait
tasklist /FI "IMAGENAME eq blender.exe" | find /I "blender.exe" >nul && (echo Waiting for the running Blender render to finish... & timeout /t 20 /nobreak >nul & goto wait)
set BL="C:\Program Files\Blender Foundation\Blender 3.4\blender.exe"
set ROOT=E:\Ember Leaf Games\Critter Crimes\advertising\Kickstarter\Asset Spread
echo start %date% %time% > fence3.log
echo Building the 3D bottlecap Capos...
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0build_capos_3d.py" -- --root "%ROOT%" >> fence3.log 2>&1
if errorlevel 1 (echo Bottlecap build FAILED, see fence3.log & echo capo build failed >> fence3.log & pause & exit /b 1)
echo Rendering the Fence clip (about 10-15 minutes)...
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Fence Tick.py" -- --root "%ROOT%" --out "%~dp0out\fence" --stills --only-still 2.45 3.45 6.0 --render --samples 24 --frames frames3 >> fence3.log 2>&1
echo end %date% %time% >> fence3.log
