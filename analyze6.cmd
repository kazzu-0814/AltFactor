@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul
set "K=C:\Program Files (x86)\Windows Kits\10"
set "V=10.0.26100.0"
set "INCLUDE=%K%\Include\%V%\um;%K%\Include\%V%\shared;%K%\Include\%V%\ucrt;%INCLUDE%"
set "LIB=%K%\Lib\%V%\um\x86;%K%\Lib\%V%\ucrt\x86;%LIB%"
cl /nologo /wd4828 /analyze /LD /O2 /MT /EHsc /std:c++17 /source-charset:utf-8 /execution-charset:utf-8 /I evidence\aviutl_plugin_sdk one\AltFactor.cpp /Fo:evidence\one.obj /link /OUT:evidence\analyze.auf /IMPLIB:evidence\one.lib /EXPORT:GetFilterTable=_GetFilterTable@0 user32.lib advapi32.lib comdlg32.lib



