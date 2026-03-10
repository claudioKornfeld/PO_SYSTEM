# 📥 CARPETA DE ENTRADA - 01_ENTRADA

## Descripción
Esta carpeta contiene todos los archivos de entrada necesarios para el sistema de Purchase Orders.

## Estructura

### 📁 maestros/
Contiene el archivo maestro principal ProductoProveedor.xlsx
- **ProductoProveedor.xlsx** - Maestro ACTUAL (siempre actualizado)
- **ProductoProveedor_YYYY-MM-DD.xlsx** - Versiones fechadas (backup/histórico)

### 📁 gecom_exports/
Archivos exportados desde el sistema Gecom:
- **ProvXArt.csv** - Productos por proveedor
- **exist.csv** - Existencias actuales
- **precios97.csv** - Lista de precios 97
- **precios98.csv** - Lista de precios 98
- **Exportación.csv** - Datos de proveedores

### 📁 historicos/
Archivos de exportaciones anteriores organizados por año-mes
- Formato: YYYY-MM/

## Instrucciones de Uso

1. **Exportar desde Gecom:**
   - Exportar todos los archivos CSV necesarios
   - Guardarlos en `gecom_exports/`

2. **Verificar archivos:**
   - Todos los CSV deben tener encoding Latin-1
   - Delimitador punto y coma (;)
   - Sin espacios en blanco iniciales

3. **Ejecutar procesamiento:**
   - El sistema leerá automáticamente desde esta carpeta
   - Generará reportes en `02_SALIDA/`

## ⚠️ IMPORTANTE

- **NO eliminar** el maestro ProductoProveedor.xlsx sin hacer backup
- **Mantener** los archivos históricos al menos 90 días
- **Verificar** que todos los archivos estén completos antes de procesar

## Formato de Archivos

### ProductoProveedor.xlsx
- Formato: Excel (.xlsx)
- Campos principales: id_ProductoProveedor, codigo_articulo, descripcion_articulo, id_proveedor, exist_Lilis, ultimo_Precio

### Archivos CSV
- Encoding: Latin-1
- Delimitador: ; (punto y coma)
- Sin BOM
