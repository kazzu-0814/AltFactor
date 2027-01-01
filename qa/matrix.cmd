@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
set "K=C:\Program Files (x86)\Windows Kits\10"
set "V=10.0.26100.0"
set "INCLUDE=%K%\Include\%V%\um;%K%\Include\%V%\shared;%K%\Include\%V%\ucrt;%INCLUDE%"
set "LIB=%K%\Lib\%V%\um\x64;%K%\Lib\%V%\ucrt\x64;%LIB%"
cl /nologo /LD /O2 /MT /EHsc /std:c++17 /I ../RC6/evidence/aviutl2_sdk qa/matrix.cpp /Fo:qa/matrix.obj /link user32.lib /OUT:qa/matrix.aux2 /IMPLIB:qa/matrix.lib

