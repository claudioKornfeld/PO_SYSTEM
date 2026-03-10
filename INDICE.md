# 📚 ÍNDICE GENERAL - SISTEMA PURCHASE ORDERS v2.0

**Navegación rápida por toda la documentación y estructura del proyecto**

---

## 🚀 INICIO RÁPIDO

### Para Usuarios Nuevos:
1. 📖 Leer [README.md](README.md) - Overview del sistema
2. 📁 Revisar [ESTRUCTURA_PROYECTO.md](ESTRUCTURA_PROYECTO.md) - Entender la organización
3. 🎯 Leer [PROXIMOS_PASOS.md](PROXIMOS_PASOS.md) - Plan de desarrollo

### Para Desarrolladores:
1. 💻 Leer [03_SCRIPTS/README.md](03_SCRIPTS/README.md) - Arquitectura del código
2. 🔧 Revisar [10_CONFIG/](10_CONFIG/) - Configuración del sistema
3. 🧪 Ver [09_DESARROLLO/](09_DESARROLLO/) - Testing y desarrollo

### Para Operadores:
1. 📥 Ver [01_ENTRADA/README.md](01_ENTRADA/README.md) - Archivos de entrada
2. 📤 Ver [02_SALIDA/README.md](02_SALIDA/README.md) - Archivos generados
3. 📋 Leer documentación de usuario (cuando esté disponible)

---

## 📁 ESTRUCTURA DE CARPETAS

```
PO_SYSTEM/
│
├── 📖 README.md                      ⭐ EMPEZAR AQUÍ
├── 📘 ESTRUCTURA_PROYECTO.md         ⭐ ENTENDER ORGANIZACIÓN
├── 🎯 PROXIMOS_PASOS.md             ⭐ PLAN DE DESARROLLO
├── 📜 CHANGELOG.md                   Historial de cambios
├── 📦 requirements.txt               Dependencias Python
├── 🚫 .gitignore                     Exclusiones Git
│
├── 01_ENTRADA/                       📥 Archivos de entrada
│   ├── README.md                     Guía de entrada
│   ├── maestros/                     Maestro ProductoProveedor
│   ├── gecom_exports/                Exportaciones Gecom
│   └── historicos/                   Archivos históricos
│
├── 02_SALIDA/                        📤 Archivos generados
│   ├── README.md                     Guía de salida
│   ├── reportes/                     Reportes ABM
│   ├── po_generadas/                 Purchase Orders
│   └── logs_proceso/                 Logs de proceso
│
├── 03_SCRIPTS/                       💻 Código fuente
│   ├── README.md                     Arquitectura del código
│   ├── core/                         Módulos principales
│   ├── utils/                        Utilidades
│   ├── config/                       Configuraciones
│   └── main_proceso_po.py            Script principal
│
├── 04_LOGS/                          📝 Sistema de logging
│   ├── diarios/                      Logs diarios
│   ├── errores/                      Logs de errores
│   └── auditoria/                    Logs de auditoría
│
├── 05_BACKUPS/                       💾 Backups automáticos
│   ├── maestros/                     Backup de maestros
│   └── base_datos/                   Backup de BD Access
│
├── 06_DOCUMENTACION/                 📚 Documentación
│   ├── tecnica/                      Doc técnica
│   ├── usuario/                      Manuales de usuario
│   └── procedimientos/               Procedimientos
│
├── 07_TEMPLATES/                     📋 Plantillas
│   ├── po_pdf/                       Templates de PO
│   └── excel_reportes/               Templates de reportes
│
├── 08_BASE_DATOS/                    🗄️ Base de datos
│   ├── access_db/                    Archivos Access
│   └── scripts_sql/                  Scripts SQL
│
├── 09_DESARROLLO/                    🧪 Desarrollo y testing
│   ├── testing/                      Tests unitarios
│   └── scripts_prueba/               Scripts de prueba
│
└── 10_CONFIG/                        ⚙️ Configuración
    ├── config.ini                    Config principal
    ├── rutas_desarrollo.ini          Rutas desarrollo
    └── rutas_produccion.ini          Rutas producción
```

---

## 📖 DOCUMENTACIÓN PRINCIPAL

### Documentos Raíz (Lectura Obligatoria)

| Documento | Descripción | Audiencia |
|-----------|-------------|-----------|
| [README.md](README.md) | Overview general del sistema | Todos |
| [ESTRUCTURA_PROYECTO.md](ESTRUCTURA_PROYECTO.md) | Detalles de organización | Desarrolladores |
| [PROXIMOS_PASOS.md](PROXIMOS_PASOS.md) | Roadmap y plan de desarrollo | Project Manager |
| [CHANGELOG.md](CHANGELOG.md) | Historial de versiones | Todos |

### Documentación por Carpeta

| Carpeta | README | Contenido |
|---------|--------|-----------|
| 01_ENTRADA | [README.md](01_ENTRADA/README.md) | Archivos de entrada esperados |
| 02_SALIDA | [README.md](02_SALIDA/README.md) | Archivos generados por sistema |
| 03_SCRIPTS | [README.md](03_SCRIPTS/README.md) | Arquitectura del código |

---

## 🔧 CONFIGURACIÓN

### Archivos de Configuración

| Archivo | Propósito | Cuándo Editar |
|---------|-----------|---------------|
| [10_CONFIG/config.ini](10_CONFIG/config.ini) | Configuración principal | Cambiar comportamiento |
| [10_CONFIG/rutas_desarrollo.ini](10_CONFIG/rutas_desarrollo.ini) | Rutas locales | Setup desarrollo |
| [10_CONFIG/rutas_produccion.ini](10_CONFIG/rutas_produccion.ini) | Rutas de red | Deploy producción |

### Cambiar de Entorno
```ini
# Editar 10_CONFIG/config.ini
[RUTAS]
environment = desarrollo  # o 'produccion'
```

---

## 💻 CÓDIGO FUENTE

### Scripts Principales

| Script | Ubicación | Función |
|--------|-----------|---------|
| main_proceso_po.py | 03_SCRIPTS/ | Script principal |
| procesador_maestro.py | 03_SCRIPTS/core/ | Actualización maestro |
| detector_cambios.py | 03_SCRIPTS/core/ | Detección ABM |
| generador_reportes.py | 03_SCRIPTS/core/ | Creación reportes |
| access_connector.py | 03_SCRIPTS/utils/ | Conector Access |
| logger.py | 03_SCRIPTS/utils/ | Sistema logging |

### Ejecución
```bash
# Desde raíz del proyecto
python 03_SCRIPTS/main_proceso_po.py

# Verificar estructura
python 03_SCRIPTS/utils/verificar_estructura.py
```

---

## 📊 FLUJO DE TRABAJO

```
1. Exportar desde Gecom
   ↓
2. Colocar archivos en 01_ENTRADA/gecom_exports/
   ↓
3. Ejecutar: python 03_SCRIPTS/main_proceso_po.py
   ↓
4. Sistema automáticamente:
   ├─ Lee configuración de 10_CONFIG/
   ├─ Hace backup en 05_BACKUPS/
   ├─ Procesa exportaciones
   ├─ Actualiza maestro en 01_ENTRADA/maestros/
   ├─ Genera reportes en 02_SALIDA/reportes/
   ├─ Sincroniza con BD en 08_BASE_DATOS/
   └─ Registra en logs 04_LOGS/
   ↓
5. Revisar reportes en 02_SALIDA/reportes/
   ↓
6. Validar y actualizar según reportes
```

---

## 🎯 ESTADO DEL PROYECTO

### ✅ Completado (v2.0 - Estructura)
- [x] Estructura de carpetas profesional
- [x] Sistema de configuración
- [x] Documentación completa
- [x] requirements.txt
- [x] .gitignore
- [x] Archivos .gitkeep

### 🔄 En Desarrollo
- [ ] Modularización del código
- [ ] Sistema de logging
- [ ] Conector Access
- [ ] Backups automáticos
- [ ] Tests unitarios

### 📋 Planificado
- [ ] Formulario de PO
- [ ] Generación de PDF
- [ ] Numerador automático
- [ ] Dashboard
- [ ] Integración ERP

---

## 🔍 BÚSQUEDA RÁPIDA

### ¿Necesitas...?

**...entender la estructura del proyecto?**
→ Lee [ESTRUCTURA_PROYECTO.md](ESTRUCTURA_PROYECTO.md)

**...ejecutar el sistema?**
→ Lee [03_SCRIPTS/README.md](03_SCRIPTS/README.md)

**...saber qué archivos poner?**
→ Lee [01_ENTRADA/README.md](01_ENTRADA/README.md)

**...entender los reportes generados?**
→ Lee [02_SALIDA/README.md](02_SALIDA/README.md)

**...cambiar configuración?**
→ Edita [10_CONFIG/config.ini](10_CONFIG/config.ini)

**...saber qué viene después?**
→ Lee [PROXIMOS_PASOS.md](PROXIMOS_PASOS.md)

**...ver cambios de versión?**
→ Lee [CHANGELOG.md](CHANGELOG.md)

**...instalar dependencias?**
→ `pip install -r requirements.txt`

**...verificar la instalación?**
→ `python 03_SCRIPTS/utils/verificar_estructura.py`

---

## 📞 SOPORTE

### Documentación
- **General:** README.md
- **Técnica:** 06_DOCUMENTACION/tecnica/
- **Usuario:** 06_DOCUMENTACION/usuario/
- **Procedimientos:** 06_DOCUMENTACION/procedimientos/

### Logs
- **Operación:** 04_LOGS/diarios/
- **Errores:** 04_LOGS/errores/
- **Auditoría:** 04_LOGS/auditoria/

### Testing
- **Tests:** 09_DESARROLLO/testing/
- **Pruebas:** 09_DESARROLLO/scripts_prueba/

---

## 🚀 EMPEZAR AHORA

### Para Desarrollar:
```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Verificar estructura
python 03_SCRIPTS/utils/verificar_estructura.py

# 3. Configurar rutas (editar config.ini)

# 4. Empezar a desarrollar
```

### Para Usar (cuando esté listo):
```bash
# 1. Poner archivos en 01_ENTRADA/gecom_exports/

# 2. Ejecutar
python 03_SCRIPTS/main_proceso_po.py

# 3. Revisar reportes en 02_SALIDA/reportes/
```

---

## 📅 VERSIONES

- **v1.0** (2026-01-30) - Script monolítico funcional
- **v2.0** (2026-02-11) - Estructura profesional completa ⭐ ACTUAL
- **v2.1** (Planificado) - Código modular + logging
- **v3.0** (Planificado) - Generador de PO
- **v4.0** (Planificado) - Dashboard y API

---

## 🎉 ¡BIENVENIDO AL PROYECTO!

Este índice te ayudará a navegar por toda la documentación.

**Próximo paso:** Lee el [README.md](README.md) principal

---

**Última actualización:** 2026-02-11  
**Versión:** 2.0  
**Estado:** Estructura completa ✅
