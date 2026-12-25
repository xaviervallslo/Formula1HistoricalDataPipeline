@echo off
setlocal
rem pushd admite carpetas de red: les asigna una letra de unidad temporal
pushd "%~dp0" || goto :fallo
title Actualizar datos de Formula 1

set "PYBASE="
where py >nul 2>nul && set "PYBASE=py -3"
if not defined PYBASE where python >nul 2>nul && set "PYBASE=python"
if not defined PYBASE (
    echo No encuentro Python. Instalalo desde https://www.python.org y vuelve a probar.
    goto :fallo
)

rem El entorno va en este PC, no en el proyecto: asi sirve desde varios equipos
set "ENTORNO=%LOCALAPPDATA%\formula1-powerbi\venv"
if not exist "%ENTORNO%\Scripts\python.exe" (
    echo [1/4] Preparando el entorno, solo la primera vez...
    %PYBASE% -m venv "%ENTORNO%" || goto :fallo
)
set "PY=%ENTORNO%\Scripts\python.exe"
"%PY%" -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto :fallo

echo [2/4] Descargando de formula1.com. Tarda varios minutos...
if exist "data\raw\F1.xlsx" copy /y "data\raw\F1.xlsx" "data\raw\F1_anterior.xlsx" >nul
"%PY%" -u src\extraer.py || goto :fallo

echo [3/4] Limpiando los datos...
"%PY%" src\transformar.py || goto :fallo

echo [4/4] Comprobando la calidad de los datos...
"%PY%" -m pytest -q -p no:cacheprovider tests || goto :fallo

echo.
echo LISTO. Abre powerbi\F1_Historia.pbix y pulsa Actualizar.
popd
pause
exit /b 0

:fallo
echo.
echo ALGO HA FALLADO. Haz una captura de esta ventana antes de cerrarla.
echo El Excel previo a la descarga, si se llego a ella, esta en data\raw\F1_anterior.xlsx
popd
pause
exit /b 1
