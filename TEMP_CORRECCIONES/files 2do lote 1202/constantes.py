#!/usr/bin/env python3
"""
Módulo de Constantes - VERSIÓN COMPLETA
Define todas las constantes globales cargadas desde config.ini
"""

import configparser
from pathlib import Path
from datetime import datetime


def cargar_constantes():
    """
    Carga constantes desde archivo config.ini
    
    Returns:
        ConfigParser: Objeto configuración
    """
    config = configparser.ConfigParser()
    
    # Ruta al archivo config.ini
    base_dir = Path(__file__).parent.parent.parent  # Sube 3 niveles desde config/
    config_file = base_dir / '10_CONFIG' / 'config.ini'
    
    if not config_file.exists():
        raise FileNotFoundError(f"No se encuentra config.ini en: {config_file}")
    
    config.read(config_file, encoding='utf-8')
    
    return config


# Cargar configuración
config = cargar_constantes()

# ============================================================================
# INFORMACIÓN DEL SISTEMA
# ============================================================================

SISTEMA = "Purchase Orders System"
VERSION = "2.0"
AUTOR = "PO Team"
EMPRESA = "Tu Empresa"
FECHA_VERSION = "2026-02-12"
DESCRIPCION = "Sistema de gestión de Purchase Orders para proveedores internacionales"

# ============================================================================
# ENTORNO
# ============================================================================

ENTORNO = config.get('RUTAS', 'environment', fallback='desarrollo')
MODO_DEBUG = ENTORNO == 'desarrollo'

# ============================================================================
# ARCHIVOS DE ENTRADA
# ============================================================================

ARCHIVOS_ENTRADA = {
    'provxart': config.get('ARCHIVOS_ENTRADA', 'provxart', fallback='ProvXArt.csv'),
    'existencias': config.get('ARCHIVOS_ENTRADA', 'existencias', fallback='exist.csv'),
    'precios_97': config.get('ARCHIVOS_ENTRADA', 'precios_97', fallback='precios97.csv'),
    'precios_98': config.get('ARCHIVOS_ENTRADA', 'precios_98', fallback='precios98.csv'),
    'proveedores': config.get('ARCHIVOS_ENTRADA', 'proveedores', fallback='Exportación.csv'),
}

# ============================================================================
# ARCHIVOS DE SALIDA
# ============================================================================

ARCHIVOS_SALIDA = {
    'maestro': config.get('ARCHIVOS_SALIDA', 'maestro', fallback='ProductoProveedor.csv'),
    'reporte_altas': config.get('ARCHIVOS_SALIDA', 'reporte_altas', fallback='Reporte_Altas.xlsx'),
    'reporte_cambios': config.get('ARCHIVOS_SALIDA', 'reporte_cambios', fallback='Reporte_Cambios.xlsx'),
    'lista_proveedores': config.get('ARCHIVOS_SALIDA', 'lista_proveedores', fallback='Lista_Proveedores.xlsx'),
}

# ============================================================================
# CONFIGURACIÓN CSV
# ============================================================================

CSV_ENCODING = config.get('CSV', 'encoding', fallback='latin-1')
CSV_DELIMITER = config.get('CSV', 'delimiter', fallback=';')
CSV_QUOTECHAR = config.get('CSV', 'quotechar', fallback='"')
CSV_DECIMAL = config.get('CSV', 'decimal', fallback=',')
CSV_THOUSANDS = config.get('CSV', 'thousands', fallback='.')

# ============================================================================
# CONFIGURACIÓN DE LIMPIEZA DE DATOS
# ============================================================================

LONGITUD_CODIGO = 13  # Longitud esperada de códigos de producto
FORMATO_PRECIO_EUROPEO = True  # True = usa coma como decimal, False = usa punto

# ============================================================================
# COLUMNAS DE ARCHIVOS
# ============================================================================

# Columnas de ProvXArt.csv
COLUMNAS_PROVXART = {
    'codigo': 'Código',
    'nombre': 'Nombre',
    'proveedor_1': 'Pr1',
    'proveedor_2': 'Pr2',
    'proveedor_3': 'Pr3',
}

# Columnas de exist.csv
COLUMNAS_EXIST = {
    'codigo': 'Código',
    'articulo': '  Artículo  ',  # Notar los espacios
    'existencia': 'Existencia',
}

# Columnas de Exportación.csv (Proveedores)
COLUMNAS_PROVEEDORES = {
    'id': 'Código',  # ID del proveedor
    'codigo': 'Código',  # Alias para reportes
    'nombre': 'Nombre',
    'es_proveedor': 'EsProveedor',  # 'S' o 'N'
    'pais': 'PA',  # Código de país (1 = Nacional, otros = Internacional)
    'domicilio': 'Domicilio',
    'telefonos': 'Teléfonos',
    'email': 'E-Mail',
}

# Columnas del maestro ProductoProveedor.csv
COLUMNAS_MAESTRO = {
    'id_producto_proveedor': 'id_ProductoProveedor',
    'codigo': 'Código',
    'nombre': 'Nombre',
    'id_proveedor': 'id_Proveedor',
    'existencia': 'Existencia',
    'precio_lista_97': 'Precio lista 97',
    'precio_lista_98': 'Precio lista 98',
}

# Alias para compatibilidad (algunos módulos usan CAMPOS en lugar de COLUMNAS)
CAMPOS_MAESTRO = COLUMNAS_MAESTRO
CAMPOS_PROVXART = COLUMNAS_PROVXART
CAMPOS_EXIST = COLUMNAS_EXIST
CAMPOS_PROVEEDORES = COLUMNAS_PROVEEDORES

# ============================================================================
# COLUMNAS DE REPORTES
# ============================================================================

# Columnas del reporte de ALTAS
COLUMNAS_REPORTE_ALTAS = [
    'ID Producto-Proveedor',
    'Código',
    'Descripción',
    'ID Proveedor',
    'Precio',
]

# Columnas del reporte de CAMBIOS
COLUMNAS_REPORTE_CAMBIOS = [
    'ID Producto-Proveedor',
    'Código',
    'Descripción Anterior',
    'Descripción Nueva',
]

# ============================================================================
# PREFIJOS DE ARCHIVOS DE SALIDA
# ============================================================================

PREFIJOS_REPORTES = {
    'altas': 'Reporte_Altas_',
    'cambios': 'Reporte_Cambios_',
    'bajas': 'Reporte_Bajas_',
    'proveedores': 'Lista_Proveedores_',
    'maestro': 'ProductoProveedor_',
}

# ============================================================================
# CONFIGURACIÓN DE PROCESAMIENTO
# ============================================================================

BACKUP_ANTES_ACTUALIZAR = True  # Crear backup antes de actualizar maestro

# ============================================================================
# REGLAS DE NEGOCIO
# ============================================================================

# Detección de cambios
TOLERANCIA_PRECIO = config.getfloat('REGLAS_NEGOCIO', 'tolerancia_precio', fallback=0.01)
DETECTAR_BAJAS = config.getboolean('REGLAS_NEGOCIO', 'detectar_bajas', fallback=False)

# Backups
CREAR_BACKUPS = config.getboolean('REGLAS_NEGOCIO', 'crear_backups', fallback=True)
MAX_BACKUPS = config.getint('REGLAS_NEGOCIO', 'max_backups', fallback=10)

# Validaciones
VALIDAR_PRECIOS = config.getboolean('REGLAS_NEGOCIO', 'validar_precios', fallback=True)
PRECIO_MINIMO = config.getfloat('REGLAS_NEGOCIO', 'precio_minimo', fallback=0.01)
PRECIO_MAXIMO = config.getfloat('REGLAS_NEGOCIO', 'precio_maximo', fallback=999999.99)

# ============================================================================
# FORMATO DE REPORTES
# ============================================================================

FORMATO_FECHA = config.get('REPORTES', 'formato_fecha', fallback='%Y-%m-%d')
FORMATO_FECHA_HORA = config.get('REPORTES', 'formato_fecha_hora', fallback='%Y-%m-%d %H:%M:%S')
INCLUIR_TIMESTAMP = config.getboolean('REPORTES', 'incluir_timestamp', fallback=True)

# Estilos de Excel
EXCEL_HEADER_COLOR = config.get('REPORTES', 'header_color', fallback='4472C4')
EXCEL_HEADER_FONT_COLOR = config.get('REPORTES', 'header_font_color', fallback='FFFFFF')
EXCEL_ALT_ROW_COLOR = config.get('REPORTES', 'alt_row_color', fallback='E7E6E6')

# ============================================================================
# CONFIGURACIÓN DE LOGGING
# ============================================================================

LOG_NIVEL = config.get('LOGGING', 'nivel', fallback='INFO')
LOG_FORMATO = config.get('LOGGING', 'formato', 
    fallback='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
LOG_FECHA_FORMATO = config.get('LOGGING', 'fecha_formato', fallback='%Y-%m-%d %H:%M:%S')

# Tamaño de archivos de log
LOG_MAX_BYTES = config.getint('LOGGING', 'max_bytes', fallback=10485760)  # 10MB
LOG_BACKUP_COUNT = config.getint('LOGGING', 'backup_count', fallback=5)

# ============================================================================
# CÓDIGOS DE PAÍSES (para uso futuro)
# ============================================================================

# Diccionario de códigos de países
# Nota: Esta tabla será completada más adelante según necesidades
CODIGOS_PAISES = {
    1: 'Argentina',  # Nacional
    2: 'Brasil',
    3: 'Chile',
    4: 'Uruguay',
    5: 'Paraguay',
    # Otros códigos se agregarán cuando sea necesario
}

# ============================================================================
# CÓDIGOS DE ESTADO
# ============================================================================

ESTADO_ACTIVO = 'A'
ESTADO_INACTIVO = 'I'
ESTADO_PENDIENTE = 'P'

# ============================================================================
# MENSAJES DEL SISTEMA
# ============================================================================

MENSAJES = {
    'inicio': f'Iniciando {SISTEMA} v{VERSION}',
    'fin': 'Proceso finalizado correctamente',
    'error': 'Se produjo un error en el proceso',
    'sin_cambios': 'No se detectaron cambios',
}

# ============================================================================
# VALORES POR DEFECTO
# ============================================================================

EXISTENCIA_DEFAULT = 0
PRECIO_DEFAULT = 0.0
PROVEEDOR_DEFAULT = 0

# ============================================================================
# SEPARADORES Y FORMATOS
# ============================================================================

SEPARADOR_ID = '_'  # Separador para id_ProductoProveedor (codigo_idproveedor)
LINEA_SEPARADORA = '=' * 80
FECHA_HOY = datetime.now().strftime(FORMATO_FECHA)
TIMESTAMP_ACTUAL = datetime.now().strftime(FORMATO_FECHA_HORA)

# ============================================================================
# FUNCIÓN DE AYUDA PARA DEBUGGING
# ============================================================================

def mostrar_constantes():
    """Imprime todas las constantes cargadas"""
    print(LINEA_SEPARADORA)
    print("CONSTANTES DEL SISTEMA")
    print(LINEA_SEPARADORA)
    
    print("\nINFORMACIÓN DEL SISTEMA:")
    print(f"  SISTEMA              = {SISTEMA}")
    print(f"  VERSION              = {VERSION}")
    print(f"  AUTOR                = {AUTOR}")
    print(f"  EMPRESA              = {EMPRESA}")
    print(f"  FECHA_VERSION        = {FECHA_VERSION}")
    print(f"  ENTORNO              = {ENTORNO}")
    print(f"  MODO_DEBUG           = {MODO_DEBUG}")
    
    print("\nARCHIVOS DE ENTRADA:")
    for k, v in ARCHIVOS_ENTRADA.items():
        print(f"  {k:20} = {v}")
    
    print("\nARCHIVOS DE SALIDA:")
    for k, v in ARCHIVOS_SALIDA.items():
        print(f"  {k:20} = {v}")
    
    print("\nCONFIGURACIÓN CSV:")
    print(f"  encoding             = {CSV_ENCODING}")
    print(f"  delimiter            = {CSV_DELIMITER}")
    print(f"  quotechar            = {CSV_QUOTECHAR}")
    print(f"  decimal              = {CSV_DECIMAL}")
    print(f"  thousands            = {CSV_THOUSANDS}")
    
    print("\nLIMPIEZA DE DATOS:")
    print(f"  longitud_codigo      = {LONGITUD_CODIGO}")
    print(f"  formato_precio_eur   = {FORMATO_PRECIO_EUROPEO}")
    
    print("\nCOLUMNAS PROVEEDORES:")
    for k, v in COLUMNAS_PROVEEDORES.items():
        print(f"  {k:20} = {v}")
    
    print("\nREGLAS DE NEGOCIO:")
    print(f"  tolerancia_precio    = {TOLERANCIA_PRECIO}")
    print(f"  detectar_bajas       = {DETECTAR_BAJAS}")
    print(f"  crear_backups        = {CREAR_BACKUPS}")
    print(f"  max_backups          = {MAX_BACKUPS}")
    print(f"  validar_precios      = {VALIDAR_PRECIOS}")
    print(f"  precio_minimo        = {PRECIO_MINIMO}")
    print(f"  precio_maximo        = {PRECIO_MAXIMO}")
    
    print("\nFORMATO REPORTES:")
    print(f"  formato_fecha        = {FORMATO_FECHA}")
    print(f"  formato_fecha_hora   = {FORMATO_FECHA_HORA}")
    print(f"  incluir_timestamp    = {INCLUIR_TIMESTAMP}")
    
    print("\nLOGGING:")
    print(f"  log_nivel            = {LOG_NIVEL}")
    print(f"  log_max_bytes        = {LOG_MAX_BYTES}")
    print(f"  log_backup_count     = {LOG_BACKUP_COUNT}")
    
    print("\nFECHAS:")
    print(f"  fecha_hoy            = {FECHA_HOY}")
    print(f"  timestamp_actual     = {TIMESTAMP_ACTUAL}")
    
    print(LINEA_SEPARADORA)


# ============================================================================
# EXPORTACIONES
# ============================================================================

__all__ = [
    # Sistema
    'SISTEMA', 'VERSION', 'AUTOR', 'EMPRESA', 'FECHA_VERSION', 'DESCRIPCION',
    'ENTORNO', 'MODO_DEBUG',
    
    # Archivos
    'ARCHIVOS_ENTRADA', 'ARCHIVOS_SALIDA',
    
    # CSV
    'CSV_ENCODING', 'CSV_DELIMITER', 'CSV_QUOTECHAR', 'CSV_DECIMAL', 'CSV_THOUSANDS',
    
    # Limpieza de datos
    'LONGITUD_CODIGO', 'FORMATO_PRECIO_EUROPEO',
    
    # Columnas
    'COLUMNAS_PROVXART', 'COLUMNAS_EXIST', 'COLUMNAS_PROVEEDORES', 'COLUMNAS_MAESTRO',
    
    # Alias de columnas (compatibilidad)
    'CAMPOS_MAESTRO', 'CAMPOS_PROVXART', 'CAMPOS_EXIST', 'CAMPOS_PROVEEDORES',
    
    # Reglas de negocio
    'TOLERANCIA_PRECIO', 'DETECTAR_BAJAS', 'CREAR_BACKUPS', 'MAX_BACKUPS',
    'VALIDAR_PRECIOS', 'PRECIO_MINIMO', 'PRECIO_MAXIMO',
    
    # Reportes
    'FORMATO_FECHA', 'FORMATO_FECHA_HORA', 'INCLUIR_TIMESTAMP',
    'EXCEL_HEADER_COLOR', 'EXCEL_HEADER_FONT_COLOR', 'EXCEL_ALT_ROW_COLOR',
    
    # Logging
    'LOG_NIVEL', 'LOG_FORMATO', 'LOG_FECHA_FORMATO', 'LOG_MAX_BYTES', 'LOG_BACKUP_COUNT',
    
    # Países
    'CODIGOS_PAISES',
    
    # Estados
    'ESTADO_ACTIVO', 'ESTADO_INACTIVO', 'ESTADO_PENDIENTE',
    
    # Mensajes
    'MENSAJES',
    
    # Defaults
    'EXISTENCIA_DEFAULT', 'PRECIO_DEFAULT', 'PROVEEDOR_DEFAULT',
    
    # Formatos
    'SEPARADOR_ID', 'LINEA_SEPARADORA', 'FECHA_HOY', 'TIMESTAMP_ACTUAL',
    
    # Funciones
    'mostrar_constantes',
]


if __name__ == "__main__":
    # Test del módulo
    mostrar_constantes()
