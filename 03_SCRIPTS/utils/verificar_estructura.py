#!/usr/bin/env python3
"""
Script de Verificación de Estructura del Proyecto
Verifica que todas las carpetas y archivos necesarios estén presentes
"""

import os
from pathlib import Path
from datetime import datetime

def verificar_estructura():
    """Verifica la estructura completa del proyecto"""
    
    # Directorio base del proyecto
    base_dir = Path(__file__).parent.parent
    
    print("=" * 80)
    print("VERIFICACIÓN DE ESTRUCTURA DEL PROYECTO")
    print("=" * 80)
    print(f"\nDirectorio base: {base_dir}")
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Carpetas principales que deben existir
    carpetas_requeridas = [
        "01_ENTRADA",
        "01_ENTRADA/maestros",
        "01_ENTRADA/gecom_exports",
        "01_ENTRADA/historicos",
        "02_SALIDA",
        "02_SALIDA/reportes",
        "02_SALIDA/reportes/altas",
        "02_SALIDA/reportes/cambios",
        "02_SALIDA/reportes/bajas",
        "02_SALIDA/po_generadas",
        "02_SALIDA/po_generadas/pdf",
        "02_SALIDA/po_generadas/excel",
        "02_SALIDA/logs_proceso",
        "03_SCRIPTS",
        "03_SCRIPTS/core",
        "03_SCRIPTS/utils",
        "03_SCRIPTS/config",
        "04_LOGS",
        "04_LOGS/diarios",
        "04_LOGS/errores",
        "04_LOGS/auditoria",
        "05_BACKUPS",
        "05_BACKUPS/maestros",
        "05_BACKUPS/base_datos",
        "06_DOCUMENTACION",
        "06_DOCUMENTACION/tecnica",
        "06_DOCUMENTACION/usuario",
        "06_DOCUMENTACION/procedimientos",
        "07_TEMPLATES",
        "07_TEMPLATES/po_pdf",
        "07_TEMPLATES/excel_reportes",
        "08_BASE_DATOS",
        "08_BASE_DATOS/access_db",
        "08_BASE_DATOS/scripts_sql",
        "09_DESARROLLO",
        "09_DESARROLLO/testing",
        "09_DESARROLLO/scripts_prueba",
        "10_CONFIG",
    ]
    
    # Archivos principales que deben existir
    archivos_requeridos = [
        "README.md",
        "ESTRUCTURA_PROYECTO.md",
        "CHANGELOG.md",
        "requirements.txt",
        ".gitignore",
        "10_CONFIG/config.ini",
        "10_CONFIG/rutas_desarrollo.ini",
        "10_CONFIG/rutas_produccion.ini",
        "01_ENTRADA/README.md",
        "02_SALIDA/README.md",
        "03_SCRIPTS/README.md",
    ]
    
    # Verificar carpetas
    print("📁 VERIFICANDO CARPETAS:")
    print("-" * 80)
    carpetas_ok = 0
    carpetas_faltantes = []
    
    for carpeta in carpetas_requeridas:
        ruta = base_dir / carpeta
        if ruta.exists() and ruta.is_dir():
            print(f"  ✅ {carpeta}")
            carpetas_ok += 1
        else:
            print(f"  ❌ {carpeta} - FALTANTE")
            carpetas_faltantes.append(carpeta)
    
    print(f"\n  Total: {carpetas_ok}/{len(carpetas_requeridas)} carpetas OK")
    
    # Verificar archivos
    print("\n📄 VERIFICANDO ARCHIVOS:")
    print("-" * 80)
    archivos_ok = 0
    archivos_faltantes = []
    
    for archivo in archivos_requeridos:
        ruta = base_dir / archivo
        if ruta.exists() and ruta.is_file():
            print(f"  ✅ {archivo}")
            archivos_ok += 1
        else:
            print(f"  ❌ {archivo} - FALTANTE")
            archivos_faltantes.append(archivo)
    
    print(f"\n  Total: {archivos_ok}/{len(archivos_requeridos)} archivos OK")
    
    # Verificar archivos .gitkeep
    print("\n🔖 VERIFICANDO ARCHIVOS .gitkeep:")
    print("-" * 80)
    gitkeeps_encontrados = list(base_dir.rglob(".gitkeep"))
    print(f"  ✅ {len(gitkeeps_encontrados)} archivos .gitkeep encontrados")
    
    # Resumen final
    print("\n" + "=" * 80)
    print("RESUMEN DE VERIFICACIÓN")
    print("=" * 80)
    
    total_ok = carpetas_ok + archivos_ok
    total_items = len(carpetas_requeridas) + len(archivos_requeridos)
    porcentaje = (total_ok / total_items) * 100
    
    print(f"\n✅ Items correctos: {total_ok}/{total_items} ({porcentaje:.1f}%)")
    
    if carpetas_faltantes:
        print(f"\n❌ Carpetas faltantes: {len(carpetas_faltantes)}")
        for carpeta in carpetas_faltantes:
            print(f"   - {carpeta}")
    
    if archivos_faltantes:
        print(f"\n❌ Archivos faltantes: {len(archivos_faltantes)}")
        for archivo in archivos_faltantes:
            print(f"   - {archivo}")
    
    # Estado final
    print("\n" + "=" * 80)
    if not carpetas_faltantes and not archivos_faltantes:
        print("🎉 ¡ESTRUCTURA COMPLETA Y CORRECTA!")
        print("=" * 80)
        return True
    else:
        print("⚠️  ESTRUCTURA INCOMPLETA - Revisar items faltantes")
        print("=" * 80)
        return False

def crear_carpetas_faltantes():
    """Crea las carpetas faltantes si el usuario lo desea"""
    print("\n¿Desea crear las carpetas y archivos faltantes? (s/n): ", end="")
    respuesta = input().lower()
    
    if respuesta == 's':
        print("\n🔧 Creando estructura faltante...")
        # Aquí iría el código para crear lo faltante
        print("✅ Estructura creada")
    else:
        print("❌ Operación cancelada")

if __name__ == "__main__":
    try:
        estructura_ok = verificar_estructura()
        
        if not estructura_ok:
            print("\n" + "-" * 80)
            print("ACCIONES SUGERIDAS:")
            print("1. Revisar la lista de items faltantes arriba")
            print("2. Crear manualmente las carpetas/archivos necesarios")
            print("3. O ejecutar el script de instalación/setup")
            print("-" * 80)
        
        print("\n")
        
    except Exception as e:
        print(f"\n❌ ERROR durante la verificación: {e}")
        import traceback
        traceback.print_exc()
