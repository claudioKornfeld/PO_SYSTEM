# 📤 CARPETA DE SALIDA - 02_SALIDA

## Descripción
Esta carpeta contiene todos los archivos generados automáticamente por el sistema.

## Estructura

### 📁 reportes/
Reportes de ABM (Altas, Bajas, Modificaciones)

- **altas/** - Nuevas combinaciones producto-proveedor
  - `REPORTE_ALTAS_ProductoProveedor_YYYYMMDD_HHMMSS.xlsx`
  
- **cambios/** - Modificaciones en descripciones y datos
  - `REPORTE_CAMBIOS_NOMBRE_YYYYMMDD_HHMMSS.xlsx`
  
- **bajas/** - Productos/proveedores dados de baja (futuro)

### 📁 po_generadas/
Purchase Orders emitidas

- **pdf/** - PO en formato PDF
  - `PO-2026-00001.pdf`
  
- **excel/** - PO en formato Excel
  - `PO-2026-00001.xlsx`

### 📁 logs_proceso/
Logs detallados de cada procesamiento
- `YYYY-MM-DD_proceso.log`

## Archivos Generados

### Reportes de ALTAS
**Contenido:**
- id_ProductoProveedor
- codigo_articulo
- descripcion
- id_proveedor
- precio_sugerido

**Acción requerida:** Revisar y validar cada alta antes de agregar al maestro

### Reportes de CAMBIOS
**Contenido:**
- id_ProductoProveedor
- codigo_articulo
- nombre_ANTERIOR_maestro
- nombre_NUEVO_ProvXArt

**Acción requerida:** Decidir qué nombre es correcto y actualizar si es necesario

### Purchase Orders (Futuro)
**Formato PDF:**
- Cabecera con datos de proveedor
- Detalle de productos
- Totales
- Terms of Sale, Payment Terms, Currency

**Formato Excel:**
- Mismo contenido en formato editable

## Retención de Archivos

- **Reportes:** 90 días (configurable)
- **PO generadas:** Permanente (mover a históricos después de 1 año)
- **Logs proceso:** 30 días (configurable)

## ⚠️ IMPORTANTE

- **NO modificar** archivos generados automáticamente
- **Revisar** reportes antes de tomar acciones
- **Archivar** PO importantes para auditoría
- **Limpiar** periódicamente archivos antiguos

## Automatización

Todos los archivos en esta carpeta se generan automáticamente al ejecutar:
```bash
python 03_SCRIPTS/main_proceso_po.py
```

Los nombres de archivo incluyen fecha y hora para evitar sobrescrituras.
