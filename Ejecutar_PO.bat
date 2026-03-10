@echo off
:: ejecutar_po.bat
:: Lanza el Sistema PO de Lilis S.A. sin mostrar ventana de consola.
:: Colocar en la misma carpeta que lanzador.py (03_SCRIPTS/)

:: Cambiar al directorio donde está este .bat (por si se ejecuta desde otro lugar)
cd /d "%~dp0"

:: Lanzar via VBScript para ocultar completamente la consola
wscript.exe "%~dp0lanzador_oculto.vbs"
