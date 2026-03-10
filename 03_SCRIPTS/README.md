# 💻 CARPETA DE SCRIPTS - 03_SCRIPTS

## Descripción
Esta carpeta contiene todo el código fuente Python del sistema Purchase Orders.

## Estructura

### 📁 core/
Módulos principales del sistema

- **procesador_maestro.py** - Actualización del archivo maestro
- **detector_cambios.py** - Detección de ABM (Altas, Bajas, Modificaciones)
- **generador_reportes.py** - Creación de reportes Excel
- **generador_po.py** - Generación de Purchase Orders (futuro)

### 📁 utils/
Funciones auxiliares y utilidades

- **limpieza_datos.py** - Funciones de limpieza y transformación
- **validaciones.py** - Validaciones de datos
- **logger.py** - Sistema de logging
- **access_connector.py** - Conector para Base de Datos Access

### 📁 config/
Configuraciones del sistema

- **rutas.py** - Gestión de rutas del sistema
- **constantes.py** - Constantes globales

### 📄 main_proceso_po.py
Script principal que ejecuta todo el flujo de procesamiento

## Uso

### Ejecución Normal
```bash
# Desde la raíz del proyecto
python 03_SCRIPTS/main_proceso_po.py

# O desde esta carpeta
python main_proceso_po.py
```

### Ejecución con Opciones
```bash
# Modo desarrollo (más logging)
python main_proceso_po.py --dev

# Solo validar sin procesar
python main_proceso_po.py --validate-only

# Procesar sin generar reportes
python main_proceso_po.py --no-reports
```

## Arquitectura

### Flujo de Ejecución
```
main_proceso_po.py
    ├─> config.rutas (carga configuración)
    ├─> utils.logger (inicializa logging)
    ├─> utils.validaciones (valida archivos entrada)
    ├─> core.procesador_maestro (actualiza maestro)
    ├─> core.detector_cambios (detecta ABM)
    ├─> core.generador_reportes (crea reportes)
    └─> utils.access_connector (guarda en BD)
```

### Módulos Principales

#### procesador_maestro.py
```python
from core.procesador_maestro import ProcesadorMaestro

procesador = ProcesadorMaestro()
procesador.cargar_datos()
procesador.actualizar_existencias()
procesador.actualizar_precios()
procesador.guardar_maestro()
```

#### detector_cambios.py
```python
from core.detector_cambios import DetectorCambios

detector = DetectorCambios()
altas = detector.detectar_altas()
cambios = detector.detectar_cambios_nombre()
bajas = detector.detectar_bajas()
```

#### generador_reportes.py
```python
from core.generador_reportes import GeneradorReportes

generador = GeneradorReportes()
generador.generar_reporte_altas(altas)
generador.generar_reporte_cambios(cambios)
```

#### access_connector.py
```python
from utils.access_connector import AccessConnector

db = AccessConnector()
db.guardar_maestro(df_maestro)
db.registrar_procesamiento(fecha, metricas)
```

## Desarrollo

### Agregar Nuevo Módulo
1. Crear archivo en carpeta correspondiente (core/utils)
2. Agregar `__init__.py` si es necesario
3. Importar en `main_proceso_po.py`
4. Actualizar esta documentación

### Testing
```bash
# Ejecutar tests
python -m pytest 09_DESARROLLO/testing/

# Test específico
python -m pytest 09_DESARROLLO/testing/test_procesador.py
```

### Logging
Todos los módulos deben usar el logger centralizado:
```python
from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Mensaje informativo")
logger.error("Error detectado")
```

## Convenciones de Código

- **PEP 8** para estilo de código
- **Docstrings** en todas las funciones
- **Type hints** en funciones principales
- **Manejo de excepciones** robusto
- **Logging** en puntos clave

## ⚠️ IMPORTANTE

- **NO hardcodear** rutas - usar config.rutas
- **Validar** todos los inputs
- **Hacer backup** antes de modificar maestro
- **Registrar** en logs todas las operaciones críticas
- **Testing** antes de merge a producción

## Próximos Desarrollos

- [ ] Refactorización del código monolítico
- [ ] Implementación de todos los módulos
- [ ] Tests unitarios completos
- [ ] Documentación de API interna
- [ ] Optimización de performance
