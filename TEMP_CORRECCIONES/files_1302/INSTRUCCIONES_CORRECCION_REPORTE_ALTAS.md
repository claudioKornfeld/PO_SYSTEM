# CORRECCIONES AL REPORTE DE ALTAS
## Sistema Purchase Orders - Fecha: 13/02/2026

---

## ✅ ARCHIVOS CORREGIDOS

Se corrigieron **4 archivos** del sistema:

1. **constantes.py** → Definición de columnas del reporte de ALTAS
2. **cargador_datos.py** → Procesamiento de ProvXArt para expandir los 5 proveedores
3. **detector_cambios.py** → Filtrado por proveedores internacionales
4. **generador_reportes.py** → Generación del reporte con columnas correctas y sin timestamp

---

## 📋 CAMBIOS REALIZADOS

### 1. **constantes.py** (`C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\constantes.py`)

**Cambio:** Definición de columnas del reporte de ALTAS

```python
# ANTES (5 columnas con precio):
COLS_REPORTE_NUEVOS = [
    'ID Producto-Proveedor',
    'Código',
    'Descripción',
    'ID Proveedor',
    'Precio'
]

# AHORA (4 columnas sin precio):
COLS_REPORTE_NUEVOS = [
    'Código',
    'Código Artículo',
    'Descripción',
    'Código Proveedor'
]
```

---

### 2. **cargador_datos.py** (`C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\cargador_datos.py`)

**Cambio:** La función `cargar_provxart()` ahora expande cada producto en hasta 5 filas (una por cada proveedor Pro.1 a Pro.5)

**ANTES:**
- Solo procesaba el primer proveedor (Pro.1)
- Generaba 1 fila por producto

**AHORA:**
- Procesa los 5 proveedores posibles (Pro.1, Pro.2, Pro.3, Pro.4, Pro.5)
- Genera hasta 5 filas por producto (una por cada proveedor que tenga)
- Crea `id_ProductoProveedor` = Código + "-" + Proveedor para cada combinación

**Columnas generadas:**
- `Código` → Código original del CSV
- `Descripción` → Descripción del producto
- `Código_limpio` → Código procesado (5 dígitos)
- `id_proveedor` → Código del proveedor (Pro.1, Pro.2, etc.)
- `id_ProductoProveedor` → ID único (ej: "01002-1259")
- `num_proveedor` → Número de proveedor (1, 2, 3, 4, o 5)

---

### 3. **detector_cambios.py** (`C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\detector_cambios.py`)

**Cambio:** La función `detectar_altas()` ahora filtra SOLO por proveedores internacionales

**ANTES:**
- Comparaba TODAS las combinaciones de ProvXArt vs Maestro (nacionales + internacionales)

**AHORA:**
- Extrae la lista de proveedores internacionales del maestro (campo `id_proveedor`)
- Filtra ProvXArt para quedarse SOLO con proveedores que están en esa lista
- Luego compara contra el maestro para detectar altas

**Flujo:**
1. Obtiene proveedores únicos del maestro → lista de proveedores internacionales
2. Filtra ProvXArt por esa lista de proveedores
3. Compara `id_ProductoProveedor` contra el maestro
4. Los que NO existen → van al reporte de ALTAS

**NOTA:** Si aparece un proveedor nuevo (que aún no está en el maestro), también se listará en ALTAS.

---

### 4. **generador_reportes.py** (`C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\generador_reportes.py`)

**Cambios:**
1. **Reporte de ALTAS:** Columnas correctas (4 columnas sin precio)
2. **Reporte de ALTAS:** Sin timestamp (reemplaza archivo anterior)
3. **Reporte de CAMBIOS:** Sin timestamp (reemplaza archivo anterior)

**Reporte de ALTAS - Columnas generadas:**

| Columna | Contenido |
|---------|-----------|
| **Código** | `id_ProductoProveedor` (ej: "01002-1259") |
| **Código Artículo** | `Código_limpio` (ej: "01002") |
| **Descripción** | Nombre del producto |
| **Código Proveedor** | `id_proveedor` (ej: "1259") |

**Nombres de archivo (SIN timestamp):**
- Reporte de ALTAS: `reporte_altas.xlsx` (reemplaza el anterior)
- Reporte de CAMBIOS: `reporte_cambios.xlsx` (reemplaza el anterior)

---

## 🔧 INSTRUCCIONES DE IMPLEMENTACIÓN

### Paso 1: Hacer Backup de los archivos originales

```bash
# Crear carpeta de backup
mkdir C:\EXTERIOR\PO_SYSTEM\05_BACKUPS\codigo_original_20260213

# Copiar archivos originales
copy C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\constantes.py C:\EXTERIOR\PO_SYSTEM\05_BACKUPS\codigo_original_20260213\
copy C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\cargador_datos.py C:\EXTERIOR\PO_SYSTEM\05_BACKUPS\codigo_original_20260213\
copy C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\detector_cambios.py C:\EXTERIOR\PO_SYSTEM\05_BACKUPS\codigo_original_20260213\
copy C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\generador_reportes.py C:\EXTERIOR\PO_SYSTEM\05_BACKUPS\codigo_original_20260213\
```

### Paso 2: Reemplazar los archivos corregidos

```bash
# Copiar archivos corregidos (desde donde los descargaste)
copy constantes.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\
copy cargador_datos.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\
copy detector_cambios.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\
copy generador_reportes.py C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\core\
```

### Paso 3: Probar el sistema

```bash
# Cambiar codificación y ejecutar
chcp 65001
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
py main_proceso_po.py
```

### Paso 4: Verificar resultados

Revisar los reportes generados:

1. **Reporte de ALTAS:**
   - Ubicación: `C:\EXTERIOR\PO_SYSTEM\02_SALIDA\reportes\altas\reporte_altas.xlsx`
   - Verificar que tenga 4 columnas: Código, Código Artículo, Descripción, Código Proveedor
   - Verificar que SOLO liste proveedores internacionales (no nacionales)

2. **Reporte de CAMBIOS:**
   - Ubicación: `C:\EXTERIOR\PO_SYSTEM\02_SALIDA\reportes\cambios\reporte_cambios.xlsx`
   - Debe estar OK (solo se quitó el timestamp)

3. **Logs:**
   - Revisar `C:\EXTERIOR\PO_SYSTEM\04_LOGS\` para ver si hay errores

---

## 🧪 VALIDACIÓN

### Test 1: Verificar expansión de proveedores
- Contar cuántos registros tiene ProvXArt.csv original
- Verificar que el DataFrame expandido tenga más registros (hasta 5x más)
- Ver en el log: "X combinaciones producto-proveedor creadas"

### Test 2: Verificar filtro de proveedores internacionales
- Ver en el log cuántos proveedores internacionales hay en el maestro
- Ver cuántas combinaciones quedaron después del filtro
- Comparar con el total de combinaciones creadas

### Test 3: Verificar columnas del reporte
- Abrir `reporte_altas.xlsx`
- Verificar que tenga exactamente 4 columnas
- Verificar que los datos sean correctos

---

## 📊 EJEMPLO DE SALIDA ESPERADA

### Reporte de ALTAS (reporte_altas.xlsx):

| Código | Código Artículo | Descripción | Código Proveedor |
|--------|-----------------|-------------|------------------|
| 01002-1259 | 01002 | PEAK FLOW PERSONAL BEST ADULTOS | 1259 |
| 01003-1259 | 01003 | PEAK FLOW PERSONAL BEST PEDIATRICO | 1259 |
| 01006-1355 | 01006 | ASPIRADOR QUIRURGICO 10000 CC | 1355 |

---

## ⚠️ NOTAS IMPORTANTES

1. **El sistema ahora procesa los 5 proveedores posibles de cada producto**
   - Antes: 1 fila por producto → Ahora: hasta 5 filas por producto
   - Esto aumentará significativamente el número de registros procesados

2. **Solo se reportan proveedores internacionales**
   - Los proveedores nacionales (PA = 1) se excluyen automáticamente
   - La lista de proveedores internacionales se obtiene del maestro

3. **Los archivos ya NO tienen timestamp**
   - Cada ejecución reemplaza el archivo anterior
   - Si necesitás el historial, hacé backup manual antes de ejecutar

4. **Puede aparecer un proveedor nuevo en ALTAS**
   - Si un proveedor internacional aún no está en el maestro
   - Esto es normal y esperado

---

## 🆘 TROUBLESHOOTING

### Error: "KeyError: 'Código_limpio'"
**Causa:** El DataFrame de ProvXArt no tiene la columna esperada
**Solución:** Verificar que `cargador_datos.py` se haya actualizado correctamente

### Error: "KeyError: 'id_proveedor'"
**Causa:** El DataFrame expandido no tiene la columna `id_proveedor`
**Solución:** Verificar el proceso de expansión en `cargar_provxart()`

### El reporte de ALTAS está vacío
**Causa posible 1:** No hay altas (todas las combinaciones ya están en el maestro)
**Causa posible 2:** El filtro de proveedores internacionales está excluyendo todo
**Solución:** Revisar los logs para ver cuántas combinaciones se crearon y cuántas se filtraron

### El reporte incluye proveedores nacionales
**Causa:** El filtro de proveedores internacionales no está funcionando
**Solución:** Verificar que `detector_cambios.py` se haya actualizado correctamente

---

## 📞 CONTACTO

Si hay problemas con la implementación, guardar:
1. Los logs completos de la ejecución
2. El mensaje de error exacto
3. Una muestra del archivo ProvXArt.csv (primeras 10 líneas)

Y consultar en la próxima sesión.

---

**Fecha de corrección:** 13/02/2026
**Archivos modificados:** 4
**Versión del sistema:** 2.0
