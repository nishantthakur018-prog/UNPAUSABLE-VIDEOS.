@echo off
cd /d "%~dp0"
set "B="
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender *") do if exist "%%D\blender.exe" set "B=%%D\blender.exe"
if not defined B if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe" set "B=%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe"
if not defined B (echo Blender was not found. Install it from blender.org & pause & exit /b)
"%B%" -b --python "%~dp0pc_render.py" -- test
echo.
echo Done. Send Claude the file speed_result.txt or a screenshot of this window.
pause
