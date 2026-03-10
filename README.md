# 📦 SISTEMA DE PURCHASE ORDERS (PO) - VERSIÓN 2.0
## Sistema Profesional de Gestión de Órdenes de Compra Exterior

---

## 🎯 OVERVIEW

Sistema automatizado y modular para:
- ✅ Procesamiento de exportaciones Gecom
- ✅ Actualización de maestro producto-proveedor
- ✅ Detección automática de ABM (Altas, Bajas, Modificaciones)
- ✅ Integración con Base de Datos Access
- 🚧 Generación de Purchase Orders en PDF
- 🚧 Gestión histórica de órdenes

---

## 📁 ESTRUCTURA DEL PROYECTO

```
PO_SYSTEM/
├── 01_ENTRADA/          # Archivos de entrada (Gecom exports, maestros)
├── 02_SALIDA/           # Reportes, PO generadas, logs
├── 03_SCRIPTS/          # Código fuente Python
├── 04_LOGS/             # Sistema de logging
├── 05_BACKUPS/          # Backups automáticos
├── 06_DOCUMENTACION/    # Documentación técnica y usuario
├── 07_TEMPLATES/        # Plantillas de documentos
├── 08_BASE_DATOS/       # Base de datos Access
├── 09_DESARROLLO/       # Testing y desarrollo
└── 10_CONFIG/           # Archivos de configuración
```

📖 **Ver:** [ESTRUCTURA_PROYECTO.md](ESTRUCTURA_PROYECTO.md) para detalles completos

---

## 🚀 INICIO RÁPIDO

### Instalación
```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Configurar rutas (editar 10_CONFIG/config.ini)
[RUTAS]
environment = desarrollo

# 3. Ejecutar procesamiento
python 03_SCRIPTS/main_proceso_po.py
```

### Primera Ejecución
```bash
# Verificar estructura
python 03_SCRIPTS/utils/verificar_estructura.py

# Procesar exportaciones Gecom
python 03_SCRIPTS/main_proceso_po.py
```

---

## 📊 FUNCIONALIDADES ACTUALES

### ✅ Implementado (v1.0)
- [x] Procesamiento de exportaciones Gecom
- [x] Actualización automática de maestro
- [x] Detección de ALTAS (nuevas combinaciones producto-proveedor)
- [x] Detección de CAMBIOS DE NOMBRE
- [x] Actualización automática de EXISTENCIAS
- [x] Actualización automática de PRECIOS
- [x] Generación de reportes Excel

### 🔄 En Desarrollo (v2.0)
- [ ] Estructura modular profesional
- [ ] Sistema de logging completo
- [ ] Backups automáticos
- [ ] Integración con Base de Datos Access
- [ ] Conector Access bidireccional
- [ ] Sistema de configuración por entornos

### 🚧 Próximamente (v3.0)
- [ ] Formulario de cabecera PO
- [ ] Generación de PO en PDF
- [ ] Numerador automático de PO
- [ ] Archivo histórico de PO
- [ ] Dashboard de gestión
- [ ] Alertas y notificaciones

---

## 🗂️ ARCHIVOS DE ENTRADA

| Archivo | Ubicación | Descripción |
|---------|-----------|-------------|
| `ProductoProveedor.xlsx` | `01_ENTRADA/maestros/` | Maestro producto-proveedor |
| `ProvXArt.csv` | `01_ENTRADA/gecom_exports/` | Productos por proveedor |
| `exist.csv` | `01_ENTRADA/gecom_exports/` | Existencias |
| `precios97.csv` | `01_ENTRADA/gecom_exports/` | Precios lista 97 |
| `precios98.csv` | `01_ENTRADA/gecom_exports/` | Precios lista 98 |
| `Exportación.csv` | `01_ENTRADA/gecom_exports/` | Proveedores |

---

## 📤 ARCHIVOS DE SALIDA

### Reportes ABM
- `02_SALIDA/reportes/altas/REPORTE_ALTAS_[fecha].xlsx`
- `02_SALIDA/reportes/cambios/REPORTE_CAMBIOS_[fecha].xlsx`
- `02_SALIDA/reportes/bajas/REPORTE_BAJAS_[fecha].xlsx` (futuro)

### Maestro Actualizado
- `01_ENTRADA/maestros/ProductoProveedor_[fecha].xlsx`

### Logs
- `04_LOGS/diarios/[fecha].log`
- `04_LOGS/errores/[fecha]_errores.log`

---

## 🔧 CONFIGURACIÓN

### Archivo: `10_CONFIG/config.ini`

```ini
[GENERAL]
empresa = Lilis S.A.
sistema = Purchase Orders System
version = 2.0

[RUTAS]
environment = desarrollo  # o 'produccion'

[PROCESAMIENTO]
backup_antes_actualizar = true
validar_datos = true
generar_reportes = true

[LOGS]
nivel = INFO
guardar_diarios = true
guardar_errores = true
```

### Entornos

**Desarrollo:**
```ini
# 10_CONFIG/rutas_desarrollo.ini
base_dir = C:/Users/TuUsuario/PO_SYSTEM
```

**Producción:**
```ini
# 10_CONFIG/rutas_produccion.ini
base_dir = \\servidor\compartido\PO_SYSTEM
```

---

## 🔄 FLUJO DE TRABAJO

```
1. Exportar datos desde Gecom
   ↓
2. Colocar archivos en 01_ENTRADA/gecom_exports/
   ↓
3. Ejecutar: python 03_SCRIPTS/main_proceso_po.py
   ↓
4. Sistema automáticamente:
   ├─ Hace backup del maestro
   ├─ Procesa exportaciones
   ├─ Detecta cambios (ABM)
   ├─ Actualiza maestro
   ├─ Genera reportes
   └─ Registra en logs
   ↓
5. Revisar reportes en 02_SALIDA/reportes/
   ↓
6. Validar cambios
   ↓
7. ¡Listo para usar!
```

---

## 📈 ÚLTIMOS RESULTADOS

| Métrica | Valor |
|---------|-------|
| ALTAS detectadas | 4,609 |
| Cambios de nombre | 159 |
| Existencias actualizadas | 352 |
| Precios actualizados | 527 |
| Proveedores activos | 1,677 |

**Fecha:** 30 de Enero de 2026

---

## 💾 INTEGRACIÓN ACCESS

### Tablas Principales
- `tbl_ProductoProveedor`: Maestro principal
- `tbl_PurchaseOrders`: Órdenes de compra emitidas
- `tbl_PO_Detalle`: Detalle de productos por PO
- `tbl_Proveedores`: Datos de proveedores
- `tbl_Auditoria`: Log de cambios

### Uso del Conector
```python
from utils.access_connector import AccessConnector

# Conectar
db = AccessConnector('08_BASE_DATOS/access_db/PO_Database.accdb')

# Leer tabla
df = db.leer_tabla('tbl_ProductoProveedor')

# Escribir datos
db.escribir_tabla('tbl_Auditoria', df_auditoria)

# Ejecutar consulta
resultados = db.ejecutar_query("SELECT * FROM tbl_PO WHERE fecha > #2026-01-01#")
```

---

## 🧪 TESTING

```bash
# Ejecutar todos los tests
python -m pytest 09_DESARROLLO/testing/

# Test específico
python -m pytest 09_DESARROLLO/testing/test_procesador.py

# Test con coverage
python -m pytest --cov=03_SCRIPTS 09_DESARROLLO/testing/
```

---

## 📚 DOCUMENTACIÓN

### Para Usuarios
- [Manual del Operador](06_DOCUMENTACION/usuario/manual_operador.md)
- [Guía Rápida](06_DOCUMENTACION/usuario/guia_rapida.md)

### Para Desarrolladores
- [Arquitectura del Sistema](06_DOCUMENTACION/tecnica/arquitectura.md)
- [Base de Datos](06_DOCUMENTACION/tecnica/base_datos.md)
- [Integración Access](06_DOCUMENTACION/tecnica/integracion_access.md)

### Procedimientos
- [Flujo de Procesamiento](06_DOCUMENTACION/procedimientos/flujo_procesamiento.md)
- [Procedimiento de PO](06_DOCUMENTACION/procedimientos/procedimiento_po.md)

---

## 🔐 BACKUPS

### Automáticos
- Maestro: Antes de cada actualización
- Base de datos: Diario (configurable)

### Ubicación
- `05_BACKUPS/maestros/ProductoProveedor_backup_[timestamp].xlsx`
- `05_BACKUPS/base_datos/PO_Database_backup_[timestamp].accdb`

### Restauración
```python
from utils.backup_manager import BackupManager

# Restaurar último backup
BackupManager.restaurar_ultimo_backup('maestro')

# Restaurar backup específico
BackupManager.restaurar_backup('maestro', '2026-02-11_143022')
```

---

## 🐛 SOLUCIÓN DE PROBLEMAS

### Error: "No se encuentra archivo de entrada"
→ Verificar que los archivos estén en `01_ENTRADA/gecom_exports/`

### Error: "UnicodeDecodeError"
→ Verificar encoding de archivos CSV (debe ser Latin-1)

### Error: "No se puede conectar a Access"
→ Verificar que esté instalado `pyodbc` y los drivers de Access

### Sin resultados en procesamiento
→ Revisar logs en `04_LOGS/errores/` para detalles

---

## 📞 SOPORTE

### Documentación
- `README.md` (este archivo) - Overview general
- `ESTRUCTURA_PROYECTO.md` - Detalles de estructura
- `CHANGELOG.md` - Historial de cambios
- Carpeta `06_DOCUMENTACION/` - Documentación completa

### Logs
- `04_LOGS/diarios/` - Logs de operación
- `04_LOGS/errores/` - Logs de errores
- `04_LOGS/auditoria/` - Logs de auditoría

---

## 🔄 MIGRACIÓN DESDE v1.0

```bash
# 1. Mover archivos a nueva estructura
python 03_SCRIPTS/utils/migrar_v1_to_v2.py

# 2. Verificar migración
python 03_SCRIPTS/utils/verificar_migracion.py

# 3. Ejecutar primer procesamiento
python 03_SCRIPTS/main_proceso_po.py
```

---

## 🚀 ROADMAP

### Versión 2.0 (Actual) - Q1 2026
- [x] Estructura modular profesional
- [ ] Sistema de logging completo
- [ ] Integración Access
- [ ] Backups automáticos

### Versión 3.0 - Q2 2026
- [ ] Formulario de generación de PO
- [ ] Generación de PDF
- [ ] Numerador automático

### Versión 4.0 - Q3 2026
- [ ] Dashboard web
- [ ] Alertas automáticas
- [ ] Integración con ERP

---

## 📄 LICENCIA

Sistema de uso interno exclusivo para Lilis S.A.

---

## 👨‍💻 DESARROLLO

**Versión:** 2.0  
**Estado:** En desarrollo  
**Última actualización:** 2026-02-11

---

## 🎯 PRÓXIMOS PASOS

1. ✅ Estructura de carpetas creada
2. ⬜ Migrar código actual a módulos
3. ⬜ Implementar sistema de logging
4. ⬜ Crear conector Access
5. ⬜ Escribir documentación técnica
6. ⬜ Realizar testing completo
7. ⬜ Preparar para producción

---

**¡Sistema listo para desarrollo profesional!** 🚀
