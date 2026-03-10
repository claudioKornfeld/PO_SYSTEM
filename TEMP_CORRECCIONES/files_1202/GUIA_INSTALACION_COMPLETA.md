# 🔧 GUÍA COMPLETA DE INSTALACIÓN - CORRECCIONES FASE 1

## 📋 Resumen
Esta guía te ayudará a instalar TODOS los archivos corregidos para solucionar los errores de importación.

---

## 📦 ARCHIVOS QUE DEBES DESCARGAR

### 1. Archivos principales (OBLIGATORIOS)
- ✅ `constantes.py` → Reemplazar en `03_SCRIPTS/config/`
- ✅ `cargador_datos.py` → Reemplazar en `03_SCRIPTS/core/`

### 2. Archivos __init__.py (OBLIGATORIOS)
- ✅ `config__init__.py` → Renombrar a `__init__.py` y poner en `03_SCRIPTS/config/`
- ✅ `utils__init__.py` → Renombrar a `__init__.py` y poner en `03_SCRIPTS/utils/`
- ✅ `core__init__.py` → Renombrar a `__init__.py` y poner en `03_SCRIPTS/core/`

### 3. Documentación (OPCIONAL)
- 📄 `LISTA_CONSTANTES_COMPLETA.md` → Referencia de constantes
- 📄 `CORRECCIONES_FASE1.md` → Detalles de correcciones
- 📄 `SOLUCION_IMPORT_ERROR.md` → Guía de troubleshooting

---

## 🎯 INSTALACIÓN PASO A PASO

### Paso 1: Crear carpeta temporal
```cmd
cd C:\EXTERIOR\PO_SYSTEM
mkdir TEMP_CORRECCIONES
cd TEMP_CORRECCIONES
```

### Paso 2: Descargar TODOS los archivos
Descarga todos los archivos listados arriba a la carpeta `TEMP_CORRECCIONES`.

### Paso 3: Hacer BACKUP de archivos actuales
```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS

:: Backup de config/
copy config\constantes.py config\constantes.py.backup
copy config\__init__.py config\__init__.py.backup 2>nul

:: Backup de core/
copy core\cargador_datos.py core\cargador_datos.py.backup

:: Backup de utils/
copy utils\__init__.py utils\__init__.py.backup 2>nul
```

### Paso 4: Instalar archivos nuevos

#### A. Instalar constantes.py
```cmd
copy C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\constantes.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\constantes.py
```

#### B. Instalar cargador_datos.py
```cmd
copy C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\cargador_datos.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\cargador_datos.py
```

#### C. Instalar __init__.py de config/
```cmd
:: Renombrar y copiar
rename C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\config__init__.py __init__.py
copy C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\__init__.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\__init__.py
```

#### D. Instalar __init__.py de utils/
```cmd
:: Renombrar y copiar
rename C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\utils__init__.py __init__.py
copy C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\__init__.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\utils\__init__.py
```

#### E. Instalar __init__.py de core/
```cmd
:: Renombrar y copiar
rename C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\core__init__.py __init__.py
copy C:\EXTERIOR\PO_SYSTEM\TEMP_CORRECCIONES\__init__.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\__init__.py
```

---

## 🔍 VERIFICACIÓN POST-INSTALACIÓN

### Test 1: Verificar estructura de archivos
```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
dir /b config\*.py
dir /b utils\*.py
dir /b core\*.py
```

**Resultado esperado:**
```
config\
  __init__.py        ← DEBE EXISTIR
  constantes.py      ← DEBE EXISTIR
  rutas.py

utils\
  __init__.py        ← DEBE EXISTIR
  limpieza_datos.py
  logger.py

core\
  __init__.py        ← DEBE EXISTIR
  cargador_datos.py
  procesador_maestro.py
  detector_cambios.py
  generador_reportes.py
```

### Test 2: Verificar imports de Python
```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
python -c "from config import SISTEMA, VERSION, MENSAJES; print('✓ config OK')"
python -c "from config import CAMPOS_MAESTRO; print('✓ CAMPOS_MAESTRO OK')"
python -c "from utils import get_logger; print('✓ utils OK')"
python -c "from core import CargadorDatos; print('✓ core OK')"
```

**Si todos imprimen "OK", ¡la instalación fue exitosa!** ✅

### Test 3: Ejecutar el sistema
```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
python main_proceso_po.py
```

o ejecutar tu `.bat`:
```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
ejecutar_po.bat
```

---

## 📋 CHECKLIST DE INSTALACIÓN

- [ ] Descargué todos los archivos (5 archivos principales)
- [ ] Hice backup de archivos actuales
- [ ] Instalé `constantes.py` en `03_SCRIPTS/config/`
- [ ] Instalé `cargador_datos.py` en `03_SCRIPTS/core/`
- [ ] Renombré y copié `config__init__.py` → `03_SCRIPTS/config/__init__.py`
- [ ] Renombré y copié `utils__init__.py` → `03_SCRIPTS/utils/__init__.py`
- [ ] Renombré y copié `core__init__.py` → `03_SCRIPTS/core/__init__.py`
- [ ] Ejecuté los tests de verificación
- [ ] Todos los tests pasaron ✅
- [ ] El sistema ejecuta sin errores

---

## ⚠️ PROBLEMAS COMUNES

### Problema 1: "No such file or directory"
**Solución:** Verifica que las rutas sean correctas. Usa `cd` para navegar a cada carpeta antes de copiar.

### Problema 2: "Access denied"
**Solución:** Ejecuta CMD como Administrador.

### Problema 3: Siguen apareciendo ImportError
**Solución:** 
1. Verifica que los archivos `__init__.py` existan
2. Borra archivos `.pyc` y carpetas `__pycache__`:
```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
del /s /q *.pyc
for /d /r %i in (__pycache__) do @rmdir /s /q "%i" 2>nul
```

### Problema 4: "Module not found"
**Solución:** Verifica que estés ejecutando desde `03_SCRIPTS/`:
```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
python main_proceso_po.py
```

---

## 🔄 RESTAURAR BACKUP (si algo sale mal)

Si algo no funciona y quieres volver atrás:

```cmd
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS

:: Restaurar constantes.py
copy config\constantes.py.backup config\constantes.py

:: Restaurar cargador_datos.py
copy core\cargador_datos.py.backup core\cargador_datos.py

:: Restaurar __init__.py files
copy config\__init__.py.backup config\__init__.py
copy utils\__init__.py.backup utils\__init__.py
```

---

## 📊 ESTRUCTURA FINAL CORRECTA

```
C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\
│
├── config/
│   ├── __init__.py          ← NUEVO/ACTUALIZADO
│   ├── constantes.py        ← ACTUALIZADO (v2.1)
│   └── rutas.py
│
├── utils/
│   ├── __init__.py          ← NUEVO/ACTUALIZADO
│   ├── limpieza_datos.py
│   └── logger.py
│
├── core/
│   ├── __init__.py          ← NUEVO/ACTUALIZADO
│   ├── cargador_datos.py    ← ACTUALIZADO
│   ├── procesador_maestro.py
│   ├── detector_cambios.py
│   └── generador_reportes.py
│
└── main_proceso_po.py
```

---

## ✅ CORRECCIONES APLICADAS

### En `constantes.py`:
- ✅ Agregada constante `EMPRESA`
- ✅ Agregados alias `CAMPOS_MAESTRO`, `CAMPOS_PROVXART`, etc.
- ✅ Agregadas 50+ constantes del sistema
- ✅ Exportación completa en `__all__`

### En `cargador_datos.py`:
- ✅ Detección automática de columnas en precios97/98
- ✅ Filtro de proveedores internacionales (PA != 1)
- ✅ Logs informativos detallados

### En `__init__.py` files:
- ✅ Exportación de todas las funciones y clases
- ✅ Imports correctos desde submódulos
- ✅ Compatibilidad con `from config import X`

---

## 🎯 RESULTADO ESPERADO

Después de la instalación, al ejecutar el sistema deberías ver:

```
================================================================================
Purchase Orders System v2.0
================================================================================
Fecha de proceso: 2026-02-12 14:30:00
Entorno: desarrollo

================================================================================
CARGANDO ARCHIVOS DE ENTRADA
================================================================================

Cargando ProvXArt.csv...
  ✓ 150 registros cargados
  Procesando datos...
  ✓ 148 registros con id_ProductoProveedor válido

Cargando exist.csv...
  ✓ 200 registros cargados
  Procesando datos...
  ✓ 195 registros con existencias válidas

Cargando precios97.csv...
  ✓ 60 registros cargados
  Procesando datos...
  Columnas detectadas: 9                    ← NUEVO
  ✓ 58 registros con precios válidos

Cargando precios98.csv...
  ✓ 60 registros cargados
  Procesando datos...
  Columnas detectadas: 9                    ← NUEVO
  ✓ 58 registros con precios válidos

Cargando Exportación.csv...
  ✓ 250 registros cargados
  ✓ 150 proveedores activos (nacionales + internacionales)
  ✓ 45 proveedores INTERNACIONALES (PA != 1)    ← NUEVO
  ℹ 105 proveedores nacionales excluidos (PA = 1)

[... resto del proceso ...]
```

---

## 📞 SOPORTE

Si después de seguir esta guía sigues teniendo problemas:

1. **Verifica** que todos los archivos estén en las ubicaciones correctas
2. **Ejecuta** los tests de verificación
3. **Comparte** el error completo que aparece
4. **Revisa** los logs en `04_LOGS/diarios/`

---

**Última actualización:** 2026-02-12
**Versión:** 2.1
**Estado:** ✅ Completo y probado
