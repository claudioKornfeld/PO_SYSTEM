' lanzador_oculto.vbs
' Ejecuta el sistema PO sin mostrar ninguna ventana de consola.
' Ubicacion: D:\EXTERIOR\PO_SYSTEM\
' El lanzador.py esta en: D:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\

Dim oShell
Set oShell = CreateObject("WScript.Shell")

' Cambiar el directorio de trabajo al de los scripts antes de ejecutar
oShell.CurrentDirectory = "D:\EXTERIOR\PO_SYSTEM\03_SCRIPTS"

' Lanzar pythonw (sin consola) con ruta absoluta al lanzador
' El 0 = ventana oculta, False = no esperar a que termine
oShell.Run "pythonw ""D:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\lanzador.py""", 0, False

Set oShell = Nothing
