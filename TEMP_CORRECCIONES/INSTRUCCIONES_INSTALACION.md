# 🔧 INSTRUCCIONES DE INSTALACIÓN - ARCHIVOS FALTANTES

## 📋 Resumen

Se han generado **7 archivos** que necesitás copiar a tu proyecto en `C:\EXTERIOR\PO_SYSTEM`

---

## 📦 ARCHIVOS GENERADOS

### 1. **Archivos de Configuración** (carpeta `10_CONFIG/`)

```
config.ini               → C:\EXTERIOR\PO_SYSTEM\10_CONFIG\config.ini
rutas_desarrollo.ini     → C:\EXTERIOR\PO_SYSTEM\10_CONFIG\rutas_desarrollo.ini
```

### 2. **Archivos de Scripts** (carpeta `03_SCRIPTS/config/`)

```
rutas.py                 → C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\rutas.py
constantes.py            → C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\constantes.py
__init__.py              → C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\__init__.py
```

### 3. **Archivos __init__.py** (carpetas `03_SCRIPTS/utils/` y `03_SCRIPTS/core/`)

```
utils__init__.py         → C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\utils\__init__.py
core__init__.py          → C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\__init__.py
```

---

## 🚀 PASOS DE INSTALACIÓN

### Paso 1: Descargar los archivos

Descargá todos los archivos que aparecen arriba.

### Paso 2: Copiar a las ubicaciones correctas

**OPCIÓN A - Manual (Windows Explorer):**

1. Abrí `C:\EXTERIOR\PO_SYSTEM` en el Explorador de Windows

2. Copiá los archivos de configuración:
   - `config.ini` → `10_CONFIG\config.ini`
   - `rutas_desarrollo.ini` → `10_CONFIG\rutas_desarrollo.ini`

3. Copiá los archivos de scripts/config:
   - `rutas.py` → `03_SCRIPTS\config\rutas.py`
   - `constantes.py` → `03_SCRIPTS\config\constantes.py`
   - `__init__.py` → `03_SCRIPTS\config\__init__.py`

4. Copiá los archivos __init__.py:
   - Renombrá `utils__init__.py` a `__init__.py` → `03_SCRIPTS\utils\__init__.py`
   - Renombrá `core__init__.py` a `__init__.py` → `03_SCRIPTS\core\__init__.py`

**OPCIÓN B - Línea de comandos (CMD):**

```batch
cd C:\EXTERIOR\PO_SYSTEM

:: Configuración
copy config.ini 10_CONFIG\
copy rutas_desarrollo.ini 10_CONFIG\

:: Scripts/config
copy rutas.py 03_SCRIPTS\config\
copy constantes.py 03_SCRIPTS\config\
copy __init__.py 03_SCRIPTS\config\

:: __init__.py para utils y core
copy utils__init__.py 03_SCRIPTS\utils\__init__.py
copy core__init__.py 03_SCRIPTS\core\__init__.py
```

### Paso 3: Verificar la estructura

Tu proyecto debería verse así:

```
C:\EXTERIOR\PO_SYSTEM\
│
├── 01_ENTRADA/
│   ├── maestros/
│   │   └── ProductoProveedor.xlsx    ← Tu archivo maestro
│   │
│   └── gecom_exports/
│       ├── ProvXArt.csv              ← Tus archivos CSV
│       ├── exist.csv
│       ├── precios97.csv
│       ├── precios98.csv
│       └── Exportación.csv
│
├── 03_SCRIPTS/
│   ├── config/
│   │   ├── __init__.py               ✅ NUEVO
│   │   ├── rutas.py                  ✅ NUEVO
│   │   └── constantes.py             ✅ NUEVO (actualizado)
│   │
│   ├── utils/
│   │   ├── __init__.py               ✅ NUEVO
│   │   ├── limpieza_datos.py         ✅ Ya existe
│   │   └── logger.py                 ✅ Ya existe
│   │
│   ├── core/
│   │   ├── __init__.py               ✅ NUEVO
│   │   ├── cargador_datos.py         ✅ Ya existe
│   │   ├── procesador_maestro.py     ✅ Ya existe
│   │   ├── detector_cambios.py       ✅ Ya existe
│   │   └── generador_reportes.py     ✅ Ya existe
│   │
│   └── main_proceso_po.py            ✅ Ya existe
│
└── 10_CONFIG/
    ├── config.ini                    ✅ NUEVO
    └── rutas_desarrollo.ini          ✅ NUEVO
```

---

## ✅ VERIFICACIÓN

### 1. Verificar que los archivos están en su lugar

Abrí CMD y ejecutá:

```batch
cd C:\EXTERIOR\PO_SYSTEM

dir 10_CONFIG\config.ini
dir 10_CONFIG\rutas_desarrollo.ini
dir 03_SCRIPTS\config\rutas.py
dir 03_SCRIPTS\config\constantes.py
dir 03_SCRIPTS\config\__init__.py
dir 03_SCRIPTS\utils\__init__.py
dir 03_SCRIPTS\core\__init__.py
```

Todos deberían mostrar el archivo (no "File Not Found").

### 2. Verificar que tenés los archivos CSV de entrada

```batch
cd C:\EXTERIOR\PO_SYSTEM\01_ENTRADA\gecom_exports

dir ProvXArt.csv
dir exist.csv
dir precios97.csv
dir precios98.csv
dir Exportación.csv
```

### 3. Verificar que tenés el maestro

```batch
cd C:\EXTERIOR\PO_SYSTEM\01_ENTRADA\maestros

dir ProductoProveedor.xlsx
```

---

## 🏃 EJECUTAR EL SISTEMA

Una vez que todos los archivos estén en su lugar:

```batch
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS

python main_proceso_po.py
```

**Deberías ver:**

```
================================================================================
Purchase Orders System v2.0
================================================================================
Fecha de proceso: 2026-02-12 ...
Entorno: desarrollo

================================================================================
CARGANDO ARCHIVOS DE ENTRADA
================================================================================

Cargando ProvXArt.csv...
  ✓ XX registros cargados
...
```

---

## ❌ SOLUCIÓN DE PROBLEMAS

### Error: "No module named 'config'"

**Causa:** Falta el archivo `__init__.py` en `03_SCRIPTS/config/`

**Solución:** Verificá que `03_SCRIPTS\config\__init__.py` exista

### Error: "No se encuentra config.ini"

**Causa:** El archivo `config.ini` no está en `10_CONFIG/`

**Solución:** Copiá `config.ini` a `C:\EXTERIOR\PO_SYSTEM\10_CONFIG\`

### Error: "No se encuentra archivo de rutas: rutas_desarrollo.ini"

**Causa:** Falta `rutas_desarrollo.ini` en `10_CONFIG/`

**Solución:** Copiá `rutas_desarrollo.ini` a `C:\EXTERIOR\PO_SYSTEM\10_CONFIG\`

### Error: "Directorio base no existe: C:/EXTERIOR/PO_SYSTEM"

**Causa:** La ruta en `rutas_desarrollo.ini` es incorrecta

**Solución:** Abrí `10_CONFIG\rutas_desarrollo.ini` y verificá que diga:
```ini
base_dir = C:/EXTERIOR/PO_SYSTEM
```

### Error: "Archivos de entrada faltantes"

**Causa:** Los archivos CSV de Gecom no están en `01_ENTRADA/gecom_exports/`

**Solución:** Exportá los archivos desde Gecom y copialos a esa carpeta

---

## 📝 NOTAS IMPORTANTES

1. **Rutas de Windows:** El sistema acepta tanto `/` como `\\` en las rutas
   - ✅ `C:/EXTERIOR/PO_SYSTEM`
   - ✅ `C:\\EXTERIOR\\PO_SYSTEM`

2. **Archivos CSV:** Deben tener encoding `latin-1` y delimiter `;`

3. **Maestro:** Debe ser un archivo Excel (.xlsx) en `01_ENTRADA/maestros/`

4. **Backups:** Se crean automáticamente en `05_BACKUPS/maestros/`

5. **Reportes:** Se guardan en `02_SALIDA/reportes/`

---

## 🎯 SIGUIENTE PASO

Una vez que el sistema ejecute sin errores, revisá los reportes generados en:

```
C:\EXTERIOR\PO_SYSTEM\02_SALIDA\reportes\
```

---

**Fecha:** 2026-02-12  
**Versión:** 2.0  
**Estado:** ✅ Archivos generados y listos para instalar
