@echo off
rem  Exports the analysed project as text: out\ghidra\export\decomp.c, functions.tsv, strings.tsv
setlocal
cd /d "%~dp0..\.."
set "DEV=%CD%\..\Yamato PS2\Game 1\devtools"
for /d %%J in ("%DEV%\jdk-21*") do set "JAVA_HOME=%%J"
set "GHIDRA=%DEV%\ghidra_12.1.4_PUBLIC"
call "%GHIDRA%\support\analyzeHeadless.bat" "%CD%\out\ghidra" gatchaman ^
    -process SLPS_204.87 -noanalysis -readOnly ^
    -scriptPath "%CD%\tools\re\ghidra" -postScript ExportAll.java "%CD%\out\ghidra\export" ^
    -log "%CD%\out\ghidra\export.log" || exit /b 1
exit /b 0
