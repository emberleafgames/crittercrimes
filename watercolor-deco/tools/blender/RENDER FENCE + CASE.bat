@echo off
rem Fence clip v3 and the new Case close-up (Brian's 12/14 comments). Double-click once; takes about 25-30 minutes.
rem Step 1 builds the 3D bottlecap Capos: Asset Spread\Tokens\Capo <Owl/Turtle/Flame/Feather> 3D.blend
rem Step 2 Fence: street along the bottom, Vixcent's car hops E 23rd -> 25th, two Flame caps pop out of her Fence icon.
rem         Frames go to out\fence\frames3.
rem Step 3 Case: Owl Capone's card, two Feather caps pop out of his Case icon, each deals a crime card into his hand.
rem         Frames go to out\case\frames.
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
echo Rendering the Fence clip...
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Fence Tick.py" -- --root "%ROOT%" --out "%~dp0out\fence" --stills --only-still 2.45 3.45 6.0 --render --samples 24 --frames frames3 >> fence3.log 2>&1
echo fence end %date% %time% >> fence3.log
echo Rendering the Case clip...
%BL% -b --factory-startup --python-exit-code 1 -P "%~dp0Case Deal.py" -- --root "%ROOT%" --out "%~dp0out\case" --stills --only-still 2.2 5.5 --render --samples 24 --frames frames >> fence3.log 2>&1
echo end %date% %time% >> fence3.log
