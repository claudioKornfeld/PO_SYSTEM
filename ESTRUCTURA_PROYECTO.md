# 📁 ESTRUCTURA DEL PROYECTO - SISTEMA PURCHASE ORDERS (PO)

## 🏗️ ARQUITECTURA DE CARPETAS

```
PO_SYSTEM/
│
├── 01_ENTRADA/                          # ARCHIVOS DE ENTRADA
│   ├── maestros/                        # Archivos maestros principales
│   │   ├── ProductoProveedor.xlsx       # Maestro producto-proveedor ACTUAL
│   │   └── ProductoProveedor_YYYY-MM-DD.xlsx  # Versiones fechadas
│   │
│   ├── gecom_exports/                   # Exportaciones desde Gecom
│   │   ├── ProvXArt.csv                 # Productos por proveedor
│   │   ├── exist.csv                    # Existencias
│   │   ├── precios97.csv                # Lista de precios 97
│   │   ├── precios98.csv                # Lista de precios 98
│   │   └── Exportación.csv              # Proveedores
│   │
│   └── historicos/                      # Archivos históricos de entrada
│       └── YYYY-MM/                     # Organizados por año-mes
│
├── 02_SALIDA/                           # ARCHIVOS GENERADOS
│   ├── reportes/                        # Reportes de ABM
│   │   ├── altas/                       # Reportes de altas
│   │   ├── cambios/                     # Reportes de modificaciones
│   │   └── bajas/                       # Reportes de bajas (futuro)
│   │
│   ├── po_generadas/                    # Purchase Orders emitidas
│   │   ├── pdf/                         # PO en formato PDF
│   │   └── excel/                       # PO en formato Excel
│   │
│   └── logs_proceso/                    # Logs de cada procesamiento
│       └── YYYY-MM-DD_proceso.log
│
├── 03_SCRIPTS/                          # CÓDIGO FUENTE
│   ├── core/                            # Módulos principales
│   │   ├── __init__.py
│   │   ├── procesador_maestro.py        # Actualización de maestro
│   │   ├── detector_cambios.py          # Detección ABM
│   │   ├── generador_reportes.py        # Creación de reportes
│   │   └── generador_po.py              # Generación de PO (futuro)
│   │
│   ├── utils/                           # Utilidades y helpers
│   │   ├── __init__.py
│   │   ├── limpieza_datos.py            # Funciones de limpieza
│   │   ├── validaciones.py              # Validaciones de datos
│   │   ├── logger.py                    # Sistema de logging
│   │   └── access_connector.py          # Conector Access
│   │
│   ├── config/                          # Configuraciones
│   │   ├── __init__.py
│   │   ├── rutas.py                     # Rutas del sistema
│   │   └── constantes.py                # Constantes globales
│   │
│   └── main_proceso_po.py               # Script principal de ejecución
│
├── 04_LOGS/                             # LOGS DEL SISTEMA
│   ├── diarios/                         # Logs diarios de operación
│   │   └── YYYY-MM-DD.log
│   │
│   ├── errores/                         # Logs de errores
│   │   └── YYYY-MM-DD_errores.log
│   │
│   └── auditoria/                       # Logs de auditoría
│       └── YYYY-MM_auditoria.log
│
├── 05_BACKUPS/                          # BACKUPS AUTOMÁTICOS
│   ├── maestros/                        # Backup de maestros
│   │   └── ProductoProveedor_backup_TIMESTAMP.xlsx
│   │
│   └── base_datos/                      # Backup de BD Access
│       └── PO_Database_backup_TIMESTAMP.accdb
│
├── 06_DOCUMENTACION/                    # DOCUMENTACIÓN
│   ├── tecnica/                         # Documentación técnica
│   │   ├── arquitectura.md
│   │   ├── base_datos.md
│   │   └── integracion_access.md
│   │
│   ├── usuario/                         # Manuales de usuario
│   │   ├── manual_operador.md
│   │   └── guia_rapida.md
│   │
│   └── procedimientos/                  # Procedimientos y flujos
│       ├── flujo_procesamiento.md
│       └── procedimiento_po.md
│
├── 07_TEMPLATES/                        # PLANTILLAS
│   ├── po_pdf/                          # Templates de PO en PDF
│   │   └── template_po.html
│   │
│   └── excel_reportes/                  # Templates de reportes Excel
│       ├── template_altas.xlsx
│       └── template_cambios.xlsx
│
├── 08_BASE_DATOS/                       # BASE DE DATOS
│   ├── access_db/                       # Archivos Access
│   │   ├── PO_Database.accdb            # BD principal
│   │   └── PO_Database_dev.accdb        # BD de desarrollo
│   │
│   └── scripts_sql/                     # Scripts SQL
│       ├── crear_tablas.sql
│       └── consultas_utiles.sql
│
├── 09_DESARROLLO/                       # ENTORNO DE DESARROLLO
│   ├── testing/                         # Tests unitarios
│   │   ├── test_procesador.py
│   │   └── test_access_connector.py
│   │
│   └── scripts_prueba/                  # Scripts de prueba
│       └── test_integracion.py
│
├── 10_CONFIG/                           # ARCHIVOS DE CONFIGURACIÓN
│   ├── config.ini                       # Configuración general
│   ├── rutas_desarrollo.ini             # Rutas para desarrollo
│   └── rutas_produccion.ini             # Rutas para red empresarial
│
├── ESTRUCTURA_PROYECTO.md               # Este archivo
├── README.md                            # Documentación principal
├── CHANGELOG.md                         # Historial de cambios
├── requirements.txt                     # Dependencias Python
└── .gitignore                           # Exclusiones Git (opcional)
```

---

## 🎯 PROPÓSITO DE CADA CARPETA

### 📥 01_ENTRADA/
**Función:** Contiene todos los archivos que el sistema necesita para procesar
- `maestros/`: El archivo ProductoProveedor.xlsx principal y sus versiones
- `gecom_exports/`: Exportaciones frescas desde el sistema Gecom
- `historicos/`: Archivo de exportaciones anteriores para auditoría

### 📤 02_SALIDA/
**Función:** Todos los archivos que genera el sistema
- `reportes/`: Reportes ABM (Altas, Bajas, Modificaciones)
- `po_generadas/`: Purchase Orders emitidas en PDF y Excel
- `logs_proceso/`: Log detallado de cada procesamiento

### 💻 03_SCRIPTS/
**Función:** Todo el código fuente Python
- `core/`: Módulos principales del sistema
- `utils/`: Funciones auxiliares y herramientas
- `config/`: Configuraciones y constantes
- `main_proceso_po.py`: Script principal que ejecuta todo

### 📝 04_LOGS/
**Función:** Sistema completo de logging
- `diarios/`: Logs de operación diaria
- `errores/`: Solo errores para debugging rápido
- `auditoria/`: Registro de todas las operaciones críticas

### 💾 05_BACKUPS/
**Función:** Backups automáticos antes de modificaciones
- `maestros/`: Backup del maestro antes de cada actualización
- `base_datos/`: Backup de la BD Access periódico

### 📚 06_DOCUMENTACION/
**Función:** Toda la documentación del sistema
- `tecnica/`: Para desarrolladores y soporte técnico
- `usuario/`: Manuales para usuarios finales
- `procedimientos/`: Flujos de trabajo y procedimientos

### 📋 07_TEMPLATES/
**Función:** Plantillas para generación de documentos
- `po_pdf/`: Template HTML para generar PDFs de PO
- `excel_reportes/`: Templates de reportes Excel

### 🗄️ 08_BASE_DATOS/
**Función:** Base de datos Access y scripts SQL
- `access_db/`: Archivos .accdb (producción y desarrollo)
- `scripts_sql/`: Scripts para crear tablas y consultas

### 🧪 09_DESARROLLO/
**Función:** Entorno de desarrollo y testing
- `testing/`: Tests unitarios
- `scripts_prueba/`: Scripts para probar funcionalidades

### ⚙️ 10_CONFIG/
**Función:** Archivos de configuración del sistema
- `config.ini`: Configuración general
- `rutas_desarrollo.ini`: Rutas locales
- `rutas_produccion.ini`: Rutas de red empresarial

---

## 🔄 FLUJO DE TRABAJO

```
1. Exportar desde Gecom → 01_ENTRADA/gecom_exports/

2. Ejecutar procesamiento:
   python 03_SCRIPTS/main_proceso_po.py

3. Sistema automáticamente:
   - Lee archivos de 01_ENTRADA/
   - Hace backup en 05_BACKUPS/
   - Procesa y detecta cambios
   - Genera reportes en 02_SALIDA/reportes/
   - Actualiza maestro en 01_ENTRADA/maestros/
   - Registra todo en 04_LOGS/

4. Revisar reportes en 02_SALIDA/reportes/

5. Generar PO (futuro):
   - Usar interfaz de generación
   - PO guardada en 02_SALIDA/po_generadas/
   - Registrada en 08_BASE_DATOS/
```

---

## 🚀 MIGRACIÓN A RED EMPRESARIAL

### Desarrollo Local
```ini
# 10_CONFIG/rutas_desarrollo.ini
[RUTAS]
base_dir = C:/Users/TuUsuario/PO_SYSTEM
entrada = %(base_dir)s/01_ENTRADA
salida = %(base_dir)s/02_SALIDA
```

### Producción en Red
```ini
# 10_CONFIG/rutas_produccion.ini
[RUTAS]
base_dir = \\servidor\compartido\PO_SYSTEM
entrada = %(base_dir)s/01_ENTRADA
salida = %(base_dir)s/02_SALIDA
```

### Cambio de Entorno
```python
# Solo cambiar una línea en config:
ENVIRONMENT = 'desarrollo'  # o 'produccion'
```

---

## 📋 ARCHIVOS CLAVE PARA CREAR

### 1. requirements.txt
```
pandas>=2.0.0
openpyxl>=3.1.0
pyodbc>=4.0.0
python-dotenv>=1.0.0
reportlab>=4.0.0
```

### 2. config.ini
```ini
[GENERAL]
empresa = Lilis S.A.
sistema = Purchase Orders System
version = 2.0

[PROCESAMIENTO]
backup_antes_actualizar = true
validar_datos = true
generar_reportes = true

[LOGS]
nivel = INFO
guardar_diarios = true
guardar_errores = true
```

---

## ✅ VENTAJAS DE ESTA ESTRUCTURA

1. **Escalable**: Fácil agregar nuevas funcionalidades
2. **Mantenible**: Código organizado en módulos
3. **Auditable**: Sistema completo de logs
4. **Segura**: Backups automáticos
5. **Migrable**: Fácil cambio entre desarrollo/producción
6. **Documentada**: Documentación integrada
7. **Profesional**: Estándares de la industria

---

## 🔜 PRÓXIMOS PASOS

1. ✅ Crear estructura de carpetas
2. ⬜ Migrar código actual a módulos
3. ⬜ Implementar sistema de logging
4. ⬜ Crear configuración de rutas
5. ⬜ Implementar backups automáticos
6. ⬜ Desarrollar conector Access
7. ⬜ Crear generador de PO
8. ⬜ Escribir documentación técnica
9. ⬜ Realizar testing
10. ⬜ Migrar a red empresarial

---

**Fecha de creación:** 2026-02-11
**Versión:** 2.0
**Estado:** En desarrollo
