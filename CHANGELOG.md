# CHANGELOG - Sistema Purchase Orders (PO)

Todos los cambios notables en este proyecto serán documentados en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

---

## [2.3.0] - 2026-03-04

### 🚀 Pase a producción — entorno de red empresarial

#### `10_CONFIG/` — Archivos de configuración (nuevos)
- ✅ `config.ini` — configuración general del sistema. Controla el entorno
  activo (`environment = produccion` / `desarrollo`) y parámetros de
  archivos, reportes y logging.
- ✅ `rutas_produccion.ini` — rutas para entorno de red:
  - Sistema en `W:\EXTERIOR\PO_SYSTEM`
  - Base de datos Access en `X:\EXTERIOR\PO_Database.accdb` (unidad separada)
  - Archivos Gecom en `Z:\Gc9\`
- ✅ `rutas_desarrollo.ini` — rutas para entorno local `C:\EXTERIOR\PO_System`,
  Access apunta a `PO_Database_dev.accdb`.

#### `03_SCRIPTS/config/rutas.py` — Gestión de rutas mejorada
- ✅ Nueva propiedad `gecom_dir`: directorio de archivos Gecom configurable
  desde el `.ini`, independiente del `base_dir` del sistema.
  En producción apunta directamente a `Z:\Gc9\`.
- ✅ Nueva propiedad `access_db_path`: ruta completa al archivo `.accdb`
  leída desde el `.ini`. Permite que la BD resida en una unidad distinta
  al sistema (`X:\` vs `W:\`).
- ✅ `get_archivo_entrada()` ahora hace búsqueda **case-insensitive** en
  `gecom_dir`. El operador puede exportar `ProvXArt.csv`, `provxart.csv`
  o `PROVXART.CSV` y el sistema lo encuentra igual.

#### `03_SCRIPTS/utils/access_connector.py` — Conexión a BD actualizada
- ✅ `conectar()` usa `rutas.access_db_path` (ruta completa desde `.ini`)
  en lugar de armar la ruta concatenando carpeta + nombre fijo.
  Elimina la dependencia del nombre del entorno para encontrar el `.accdb`.
- ✅ `inicializar_base_datos()`: búsqueda de `paises.csv` migrada a
  `rutas.get_archivo_entrada()` para aprovechar la resolución
  case-insensitive y la nueva ubicación `Z:\Gc9\`.

#### `lanzador.py` — Versión actualizada
- ✅ Footer actualizado de `v2.0` a `v2.2`.

#### `ejecutar_po.bat` — Lanzador para PCs operadoras (nuevo)
- ✅ Script de arranque para distribuir en el escritorio de cada operador.
- ✅ Mapea automáticamente la unidad `W:\` si no está conectada
  (`net use` con `persistent:yes`).
- ✅ Verifica accesibilidad del sistema antes de intentar arrancar Python.
- ✅ Mensajes de error claros y sin caracteres especiales (compatible con
  todas las codificaciones de consola Windows).
- ✅ Cambia el directorio de trabajo a `W:\EXTERIOR\PO_SYSTEM_SCRIPTS\`
  antes de lanzar, garantizando que los imports relativos de Python
  funcionen correctamente.

#### `magento_import.py` — Correcciones de formato (proyecto paralelo)
- ✅ Campo `stock`: ahora exporta solo la parte entera (sin decimales).
  Antes: `15555,50` → Ahora: `15555`.
- ✅ Campo `price`: elimina puntos de miles y exporta solo la parte entera.
  Antes: `15.555,00` → Ahora: `15555`.

---

## [2.2.0] - 2026-03-03

### 🐛 Corregido

#### `detector_cambios.py` — Bug crítico: altas de proveedores nuevos
- ✅ `detectar_altas()` ahora recibe `ids_proveedores_internacionales` desde
  `tbl_Proveedores` (ya sincronizada), en lugar de leerlos del maestro
  `tbl_ProductoProveedor`.
- ✅ **Antes:** si el proveedor era nuevo (sin productos aún en el maestro),
  sus combinaciones en `ProvXArt.csv` nunca se detectaban como altas.
  Ejemplo verificado: proveedor 1094.
- ✅ **Ahora:** se usa la lista completa de proveedores internacionales de
  `tbl_Proveedores`, garantizando detección correcta de altas aunque el
  proveedor no tenga productos previos en el maestro.
- ✅ Se agrega normalización de `id_proveedor` a string entero para
  comparación segura entre el DataFrame y la lista de IDs.

#### `main_proceso_po.py` — Reordenamiento del flujo de procesamiento
- ✅ `sincronizar_proveedores()` se movió al **Paso 1**, ANTES de
  `detectar_altas()`. Antes era el último paso del flujo.
- ✅ Después de sincronizar proveedores, se lee `tbl_Proveedores` y se obtiene
  la lista de IDs de proveedores internacionales dentro de la misma conexión.
- ✅ Esa lista se pasa a `detector.detectar_todos(ids_proveedores_internacionales=...)`
  para garantizar la detección correcta de altas para proveedores nuevos.
- ✅ **Consola limpia:** el proceso solo imprime en pantalla el resumen final
  y las alertas de acción requerida. El detalle completo va al archivo de log.

### ✨ Mejorado

#### `generador_reportes.py` — Reporte de Altas enriquecido
- ✅ El reporte de ALTAS ahora incluye todas las columnas disponibles:
  `ID Producto-Proveedor`, `Código Artículo`, `Descripción`, `ID Proveedor`,
  `Nro. Proveedor (1-5)`.
- ✅ Se agregan columnas en blanco para completar manualmente:
  `Último Precio`, `Moneda`, `ANMAT / Registro`, `Observaciones`.
- ✅ Si **no hay altas**, se genera el archivo igual pero con solo encabezados
  (vacío). En una segunda ejecución sin cambios, el operador ve el archivo
  vacío confirmando que no hay pendientes.
- ✅ Si **hay altas**, se agrega una segunda hoja `ACCION_REQUERIDA` con el
  mensaje *"⚠ Hay N alta(s) para revisar y completar"* y las instrucciones
  de completado manual.
- ✅ El mensaje de alerta también se imprime en consola al finalizar el proceso.

---

## [2.1.0] - 2026-02-21

### 🔄 Migración a flujo Access-céntrico y corrección de bugs críticos

#### Cambiado
- ✅ `core/procesador_maestro.py` — Reemplazado `cargar_maestro()` (lectura de
  Excel) por `cargar_maestro_desde_access(db)`. Access es la fuente de verdad;
  el Excel ya no lo es.
- ✅ `main_proceso_po.py` — Orquestación actualizada al nuevo flujo
  Access-céntrico.
- ✅ `core/generador_po.py` — Migrada fuente de datos de productos y precios
  desde Excel a `tbl_ProductoProveedor` en Access.
- ✅ `core/ventana_po.py` — Restaurada la edición de precios en el paso 2 de
  la emisión de PO.

#### Corregido
- ✅ `utils/access_connector.py` — Aplicada `normalizar_texto()` al grabar
  descripciones en Access (métodos `aplicar_cambios_nombre()` e
  `insertar_altas()`). Resolvía el bug donde los reportes de Altas y Cambios
  persistían en ejecuciones sucesivas por diferencias residuales de formato.

#### Eliminado
- ⛔ `01_ENTRADA/maestros/productoproveedor.xlsx` como fuente de verdad del
  sistema. Puede conservarse como historial. El Excel ahora solo se genera
  como reporte de control/auditoría.

---

## [2.0.1] - 2026-02-18

### 🐛 Corrección de bugs en interfaz de emisión de PO

#### Corregido
- ✅ `core/ventana_po.py` — Campo QTY no editable al hacer doble click en el
  Treeview. Causa: `selection()` devuelve vacío en el evento `<Double-1>`
  porque la selección aún no se actualizó. Solución: reemplazado por
  `identify_row(event.y)`.
- ✅ `lanzador.py` / `core/ventana_po.py` — `mainloop()` anidado al abrir
  VentanaPO desde el lanzador. Solución: VentanaPO acepta parámetro
  `ventana_existente` (Toplevel); `ejecutar()` solo corre `mainloop()` en
  modo standalone.

---

## [2.0.0] - 2026-02-11

### 🎯 Reorganización completa del proyecto

#### Agregado
- ✅ Estructura de carpetas profesional con 10 secciones principales
- ✅ Sistema de configuración por entornos (desarrollo/producción)
- ✅ Archivos de configuración centralizados (config.ini, rutas_desarrollo.ini,
  rutas_produccion.ini)
- ✅ requirements.txt con todas las dependencias
- ✅ Módulos `config/`, `utils/` y `core/` completos
- ✅ Script principal `main_proceso_po.py` y lanzador unificado `lanzador.py`
- ✅ Clase `AccessConnector` completa (CRUD, UPSERT, auditoría).
  `inicializar_base_datos()` crea 8 tablas automáticamente.
- ✅ Sincronización maestro Excel → Access (UPSERT por id_ProductoProveedor)
- ✅ Numerador automático de POs (PO-YYYY-NNNNN). Registro en `tbl_Auditoria`.
- ✅ `GeneradorPO` + `VentanaPO` tkinter: flujo 3 pasos
  (Proveedor → Productos → Confirmar)
- ✅ Generación de PDF con ReportLab (formato Lilis S.A.)
- ✅ Historial de POs con reimpresión de PDF
- ✅ Lanzador unificado: Actualizar / Emitir PO / Historial
- ✅ Sistema de logs diarios, errores y auditoría. Backups automáticos.

---

## [1.0.0] - 2026-01-30

### 🎉 Versión inicial — Script monolítico

#### Implementado
- ✅ Script `proceso_po.py` funcional (273 líneas)
- ✅ Procesamiento de exportaciones Gecom
- ✅ Detección de ALTAS, CAMBIOS DE NOMBRE, EXISTENCIAS y PRECIOS
- ✅ Generación de reportes en Excel. Listado de proveedores.

#### Resultados del primer procesamiento
- 📊 4.609 ALTAS detectadas
- 📊 159 cambios de nombre detectados
- 📊 352 existencias actualizadas
- 📊 527 precios actualizados
- 📊 1.677 proveedores en sistema

---

## Próximas Versiones

### [2.2.x] — Mejoras de UI (pendientes)
- ⬜ Total en tiempo real mientras se cargan cantidades en paso 2
- ⬜ Filtro "solo con existencia" en paso 2
- ⬜ Cambio de estado manual de POs desde el historial (ENVIADA, RECIBIDA)
- ⬜ Configurar logger para mostrar solo WARNING+ en consola (silenciar INFO)

### [3.0.0] — Planificado para Q2 2026
- ⬜ Migración a red empresarial (rutas_produccion.ini + servidor)
- ⬜ Recepción de mercadería (RECIBIDA_PARCIAL / RECIBIDA_COMPLETA)
- ⬜ Módulo de seguimiento de POs por proveedor
- ⬜ Tabla de países completa (poblar tbl_Paises desde paises.csv de Gecom)
- ⬜ Dashboard de métricas (POs emitidas, monto total por proveedor, etc.)
- ⬜ Envío automático de PO por email al proveedor (smtplib)

### [4.0.0] — Planificado para Q3 2026
- ⬜ Interfaz web
- ⬜ Alertas automáticas
- ⬜ Integración con ERP
- ⬜ API REST
- ⬜ Reportes avanzados

---

## Convenciones de Versionado

```
MAJOR.MINOR.PATCH

MAJOR: Cambios incompatibles con versiones anteriores
MINOR: Nueva funcionalidad compatible con versiones anteriores
PATCH: Correcciones de bugs compatibles
```

---

**Mantenido por:** Equipo de Desarrollo Lilis S.A.
**Última actualización:** 2026-03-03
