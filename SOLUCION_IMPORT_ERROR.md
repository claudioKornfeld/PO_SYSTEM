# 🔧 SOLUCIÓN RÁPIDA - ImportError: cannot import name 'SISTEMA'

## ❌ Error
```
ImportError: cannot import name 'SISTEMA' from 'config.constantes'
```

## 🎯 Causa
El archivo `constantes.py` que subiste no tiene todas las constantes que otros módulos necesitan importar.

---

## ✅ SOLUCIÓN INMEDIATA

### Opción 1: Usar el archivo constantes.py actualizado (RECOMENDADO)

1. **Descarga** el archivo `constantes.py` actualizado que te envié
2. **Reemplaza** el archivo en: `C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS\config\constantes.py`
3. **Ejecuta** el .bat nuevamente

**Este archivo incluye:**
- ✅ SISTEMA = "Purchase Orders System"
- ✅ VERSION = "2.0"
- ✅ AUTOR, FECHA_VERSION
- ✅ ENTORNO
- ✅ LOG_NIVEL, LOG_FORMATO, LOG_FECHA_FORMATO
- ✅ Todas las constantes anteriores

---

### Opción 2: Diagnóstico manual (si quieres saber qué falta exactamente)

1. **Ejecuta el script de diagnóstico:**
```bash
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
python diagnostico_imports.py
```

2. El script te dirá **exactamente** qué constantes faltan

3. **Agrégalas** al archivo `config/constantes.py`

---

## 📝 CONSTANTES QUE PROBABLEMENTE FALTAN

Si no quieres descargar el archivo completo, agrega estas líneas después de `config = cargar_constantes()`:

```python
# ============================================================================
# INFORMACIÓN DEL SISTEMA
# ============================================================================

SISTEMA = "Purchase Orders System"
VERSION = "2.0"
AUTOR = "PO Team"
FECHA_VERSION = "2026-02-12"

# ============================================================================
# CONFIGURACIÓN DE LOGGING
# ============================================================================

LOG_NIVEL = config.get('LOGGING', 'nivel', fallback='INFO')
LOG_FORMATO = config.get('LOGGING', 'formato', 
    fallback='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
LOG_FECHA_FORMATO = config.get('LOGGING', 'fecha_formato', fallback='%Y-%m-%d %H:%M:%S')

# ============================================================================
# ENTORNO
# ============================================================================

ENTORNO = config.get('RUTAS', 'environment', fallback='desarrollo')
```

---

## 🔍 VERIFICACIÓN RÁPIDA

Después de actualizar `constantes.py`, verifica que tenga estas constantes:

```python
# Abre constantes.py y busca estas líneas:
SISTEMA = "Purchase Orders System"     # ✅ Debe existir
VERSION = "2.0"                        # ✅ Debe existir
ENTORNO = ...                          # ✅ Debe existir
LOG_NIVEL = ...                        # ✅ Debe existir
```

---

## 🚀 EJECUTAR DESPUÉS DE LA CORRECCIÓN

```bash
cd C:\EXTERIOR\PO_SYSTEM\03_SCRIPTS
ejecutar_po.bat
```

---

## 🐛 SI AÚN HAY ERRORES

Si después de actualizar `constantes.py` sigues teniendo errores de import:

1. **Ejecuta el diagnóstico:**
```bash
python diagnostico_imports.py
```

2. **Comparte el output completo** del diagnóstico

3. Te diré exactamente qué constante falta y dónde agregarla

---

## 📂 ARCHIVOS ACTUALIZADOS DISPONIBLES

He preparado estos archivos corregidos:

1. ✅ **constantes.py** - Con TODAS las constantes necesarias
2. ✅ **cargador_datos.py** - Con detección automática de columnas
3. ✅ **diagnostico_imports.py** - Para identificar qué falta
4. ✅ **CORRECCIONES_FASE1.md** - Documentación completa

---

## 💡 CONSEJO

Para evitar estos problemas en el futuro:

1. Nunca borres constantes de `constantes.py` sin verificar que no se usen
2. Usa el script de diagnóstico antes de hacer cambios
3. Mantén una copia de respaldo de archivos que funcionan

---

## ✅ CHECKLIST

- [ ] Descargué `constantes.py` actualizado
- [ ] Reemplacé en `03_SCRIPTS/config/constantes.py`
- [ ] Ejecuté el .bat
- [ ] El sistema corre sin errores
- [ ] Verifiqué los logs en `04_LOGS/`

---

**Si necesitas ayuda adicional, comparte:**
- El error completo que aparece
- El output del script de diagnóstico
- Las primeras líneas de tu archivo `constantes.py` actual
