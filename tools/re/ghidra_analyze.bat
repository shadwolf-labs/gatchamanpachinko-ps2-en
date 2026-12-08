@echo off
rem  Loads the game program (work\disc\SLPS_204.87) into a Ghidra project out\ghidra\gatchaman.gpr
rem  and analyses it (portable Ghidra 12.1.4 + Java 21 + Emotion Engine add-on, Yamato game 1's devtools).
rem  $gp = 0x4C9370 (from the program's .reginfo). Console only, no windows.
setlocal
cd /d "%~dp0..\.."
set "DEV=%CD%\..\Yamato PS2\Game 1\devtools"
for /d %%J in ("%DEV%\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%DEV%\ghidra_12.1.4_PUBLIC"
set "PROGRAM=%CD%\work\disc\SLPS_204.87"
if not exist "out\ghidra" mkdir "out\ghidra"
call "%GHIDRA%\support\analyzeHeadless.bat" "%CD%\out\ghidra" gatchaman ^
    -import "%PROGRAM%" -overwrite -processor r5900:LE:32:default ^
    -scriptPath "%CD%\tools\re\ghidra" -preScript SetGp.java 0x4C9370 ^
    -postScript ProgramStats.java -log "%CD%\out\ghidra\import.log" || exit /b 1
exit /b 0
