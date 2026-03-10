"""
Constantes del sistema de Purchase Orders
Configuración centralizada de columnas, mensajes y parámetros
"""

import os
from pathlib import Path
import configparser

# ============================================================================
# CONFIGURACIÓN DESDE ARCHIVO .INI
# ============================================================================

# Leer archivo de configuración
config = configparser.ConfigParser()
config_path = Path(__file__).parent.parent.parent / '10_CONFIG' / 'config.ini'

if not config_path.exists():
    raise FileNotFoundError(f"No se encuentra el archivo de configuración: {config_path}")

config.read(config_path, encoding='utf-8')

# ============================================================================
# INFORMACIÓN DEL SISTEMA
# ============================================================================

SISTEMA = {
    'nombre': config.get('GENERAL', 'nombre_sistema', fallback='Purchase Orders System'),
    'version': config.get('GENERAL', 'version', fallback='2.0'),
    'entorno': config.get('GENERAL', 'entorno', fallback='desarrollo')
}

VERSION = SISTEMA['version']

# ============================================================================
# COLUMNAS DE ARCHIVOS CSV DE GECOM
# ============================================================================

# ProvXArt.csv - Proveedores por Artículo (ACTUALIZADO CON NUEVOS NOMBRES)
COLS_PROVXART = {
    'codigo': 'Código',
    'descripcion': 'Descripción',
    'proveedor_1': 'Pro.1',  # ← CAMBIADO de 'Pr1' a 'Pro.1'
    'importe_1': 'Imp.1',    # ← CAMBIADO de 'Imp1' a 'Imp.1'
    'precio_1': 'Imp.1',     # ← Alias para compatibilidad
    'proveedor_2': 'Pro.2',  # ← CAMBIADO de 'Pr2' a 'Pro.2'
    'importe_2': 'Imp.2',    # ← CAMBIADO de 'Imp2' a 'Imp.2'
    'proveedor_3': 'Pro.3',  # ← CAMBIADO de 'Pr3' a 'Pro.3'
    'importe_3': 'Imp.3',    # ← CAMBIADO de 'Imp3' a 'Imp.3'
    'proveedor_4': 'Pro.4',  # ← CAMBIADO de 'Pr4' a 'Pro.4'
    'importe_4': 'Imp.4',    # ← CAMBIADO de 'Imp4' a 'Imp.4'
    'proveedor_5': 'Pro.5',  # ← CAMBIADO de 'Pr5' a 'Pro.5'
    'importe_5': 'Imp.5'     # ← CAMBIADO de 'Imp5' a 'Imp.5'
}

# exist.csv - Existencias
# IMPORTANTE: Los nombres de columnas tienen espacios - deben ser EXACTOS
COLS_EXIST = {
    'codigo': 'Código',
    'nombre': 'Nombre',
    'articulo': '  Artículo  ',          # ← CON ESPACIOS
    'descripcion': '         Descripción                     ',  # ← CON ESPACIOS
    'minimo': '  Mínimo ',                # ← CON ESPACIOS
    'existencia': '  Existencia ',        # ← CON ESPACIOS
    'prod_oc_fa': ' Prod./OC+FA ',        # ← CON ESPACIOS
    'np_fa': '   NP + FA   ',             # ← CON ESPACIOS
    'diferencia': '  Diferencia'          # ← CON ESPACIOS
}

# IMPORTANTE: El código usa COLUMNAS_EXIST en vez de COLS_EXIST
COLUMNAS_EXIST = COLS_EXIST

# precios97.csv y precios98.csv - Listas de precios
COLS_PRECIOS = {
    'codigo': 'Código',
    'precio': 'Precio',
    'lista': 'Lista'
}

# Exportación.csv - Datos generales de artículos
COLS_EXPORTACION = {
    'codigo': 'Código',
    'descripcion': 'Descripción',
    'rubro': 'Rubro',
    'marca': 'Marca'
}

# Columnas adicionales para proveedores (en Exportación.csv)
COLUMNAS_PROVEEDORES_FILTRO = {
    'es_proveedor': 'EsProveedor',       # Columna que indica si es proveedor activo ('S')
    'pais': 'PA',                        # Columna de país (1=nacional, !=1=internacional)
    'codigo': 'Código',                  # Código del proveedor
    'nombre': 'Nombre',                  # Nombre del proveedor
    'domicilio': 'Domicilio',            # Domicilio
    'localidad': 'Localidad',            # Localidad
    'cod_postal': 'Cod.Postal',          # Código postal
    'provincia': 'PR',                   # Provincia
    'telefonos': 'Teléfonos',            # Teléfonos
    'fax': 'Fax',                        # Fax
    'tipo_doc': 'TD',                    # Tipo de documento
    'nro_doc': 'Nro.Doc.',               # Número de documento
    'disponible': 'Disponible',          # Disponible
    'situacion_iva': 'Situación IVA',    # Situación IVA
    'comentario1': 'Comentario1',        # Comentario 1
    'comentario2': 'Comentario2',        # Comentario 2
    'vendedor': 'Vendedor',              # Vendedor
    'transporte': 'Transporte',          # Transporte
    'razon_social': 'Razón social legal', # Razón social legal
    'email': 'email Empresa',            # Email (nota el espacio)
    'es_cliente': 'EsCliente',           # Es cliente
    'ult_op': 'Ult.Op.',                 # Última operación
    'ult_venta': 'Ult.Venta'             # Última venta
}

# ============================================================================
# COLUMNAS DEL MAESTRO EXCEL
# ============================================================================

# Columnas del archivo ProductoProveedor.xlsx
COLS_MAESTRO = {
    'id_producto_proveedor': 'id_ProductoProveedor',
    'id': 'id_ProductoProveedor',  # ← Alias para compatibilidad
    'codigo': 'codigo_articulo',
    'descripcion': 'descripcion_articulo',
    'proveedor_nrocatalogo': 'proveedor_nrocatalogo',
    'proveedor_nrostock': 'proveedor_nrostock',
    'proveedor_nombre_producto': 'proveedor_nombre_producto',
    'id_proveedor': 'id_proveedor',
    'proveedor': 'id_proveedor',  # ← Alias para compatibilidad
    'unidad_compra': 'unidad_compra',
    'anmat_cod_producto': 'anmat_cod_Producto',
    'anmat_modelo': 'anmat_Modelo',
    'anmat_observaciones': 'anmat_Observaciones',
    'anmat_marca': 'anmat_Marca',
    'anmat_nombre_generico': 'anmat_nombre_generico',
    'sel': 'sel',
    'ultimo_precio': 'ultimo_Precio',
    'precio': 'ultimo_Precio',  # ← Alias para compatibilidad
    'moneda': 'Moneda',
    'detalle_adicional': 'Detalle_Adicional',
    'tiene_serie': 'tiene_Serie',
    'anmat_nro_dispone': 'anmat_nro_dispone',
    'anmat_fecha_dispone': 'anmat_fecha_dispone',
    'anmat_fecha_vencimiento': 'anmat_fecha_vencimiento',
    'anmat_familia': 'anmat_familia',
    'id_empresa': 'id_empresa',
    'anmat_nombre_modelo': 'anmat_NombreModelo',
    'existencia': 'exist_Lilis',
    'lleva_anmat': 'llevaAnmat'
}

# Orden de columnas en el maestro (para cuando se crea desde cero)
ORDEN_COLS_MAESTRO = [
    'id_ProductoProveedor',
    'codigo_articulo',
    'descripcion_articulo',
    'id_proveedor',
    'proveedor_nrocatalogo',
    'proveedor_nrostock',
    'proveedor_nombre_producto',
    'unidad_compra',
    'ultimo_Precio',
    'Moneda',
    'exist_Lilis',
    'anmat_cod_Producto',
    'anmat_Modelo',
    'anmat_Observaciones',
    'anmat_Marca',
    'anmat_nombre_generico',
    'anmat_nro_dispone',
    'anmat_fecha_dispone',
    'anmat_fecha_vencimiento',
    'anmat_familia',
    'anmat_NombreModelo',
    'sel',
    'Detalle_Adicional',
    'tiene_Serie',
    'id_empresa',
    'llevaAnmat'
]

# ============================================================================
# COLUMNAS DE REPORTES
# ============================================================================

# Reporte de cambios de nombre (4 columnas)
COLS_REPORTE_CAMBIOS_NOMBRE = [
    'ID Producto-Proveedor',
    'Código',
    'Descripción en Maestro',
    'Descripción en Gecom'
]

# Reporte de cambios generales (7 columnas - original)
COLS_REPORTE_CAMBIOS = [
    'Código',
    'Descripción',
    'Tipo de Cambio',
    'Campo Modificado',
    'Valor Anterior',
    'Valor Nuevo',
    'Fecha de Detección'
]

# Reporte de nuevos/altas (4 columnas - sin precio)
COLS_REPORTE_NUEVOS = [
    'Código',
    'Código Artículo',
    'Descripción',
    'Código Proveedor'
]

# Reporte de inactivos/bajas
COLS_REPORTE_INACTIVOS = [
    'Código',
    'Descripción',
    'Última Existencia',
    'Último Proveedor',
    'Fecha de Inactivación'
]

# Alias de compatibilidad para nombres antiguos
COLUMNAS_REPORTE_CAMBIOS = COLS_REPORTE_CAMBIOS_NOMBRE  # ← Usar el de 4 columnas por defecto
COLUMNAS_REPORTE_ALTAS = COLS_REPORTE_NUEVOS
COLUMNAS_REPORTE_BAJAS = COLS_REPORTE_INACTIVOS

# ============================================================================
# PARÁMETROS DE ARCHIVOS
# ============================================================================

# Parámetros para archivos CSV
CSV_ENCODING = config.get('ARCHIVOS', 'encoding_csv', fallback='latin-1')
CSV_DELIMITER = config.get('ARCHIVOS', 'delimiter_csv', fallback=';')

PARAMS_CSV = {
    'encoding': CSV_ENCODING,
    'delimiter': CSV_DELIMITER
}

PARAMS_EXCEL = {
    'encoding': config.get('ARCHIVOS', 'encoding_excel', fallback='utf-8'),
    'engine': 'openpyxl'
}

# ============================================================================
# PARÁMETROS DE VALIDACIÓN Y LIMPIEZA DE DATOS
# ============================================================================

# Longitud esperada del código de producto
LONGITUD_CODIGO = 5

# Formato de precios europeo (punto como separador de miles, coma como decimal)
FORMATO_PRECIO_EUROPEO = True

# ============================================================================
# ARCHIVOS DE ENTRADA
# ============================================================================

# Lista de archivos CSV que deben cargarse desde gecom_exports
ARCHIVOS_ENTRADA = {
    'provxart': 'ProvXArt.csv',
    'existencias': 'exist.csv',      # ← Clave cambiada de 'exist' a 'existencias'
    'precios_97': 'precios97.csv',   # ← Clave cambiada de 'precios97' a 'precios_97'
    'precios_98': 'precios98.csv',   # ← Clave cambiada de 'precios98' a 'precios_98'
    'proveedores': 'Exportación.csv' # ← Clave cambiada de 'exportacion' a 'proveedores'
}

# ============================================================================
# PARÁMETROS DE REPORTES
# ============================================================================

FORMATO_FECHA = config.get('REPORTES', 'formato_fecha', fallback='%%Y-%%m-%%d')
FORMATO_DATETIME = config.get('REPORTES', 'formato_datetime', fallback='%%Y-%%m-%%d %%H:%%M:%%S')
INCLUIR_TIMESTAMP = config.getboolean('REPORTES', 'incluir_timestamp', fallback=True)

# ============================================================================
# PARÁMETROS DE LOGGING
# ============================================================================

LOG_NIVEL = config.get('LOGGING', 'nivel', fallback='INFO')
LOG_FORMATO = config.get('LOGGING', 'formato',
    fallback='%%(asctime)s - %%(name)s - %%(levelname)s - %%(message)s')
LOG_GUARDAR = config.getboolean('LOGGING', 'guardar_log', fallback=True)

# ============================================================================
# PARÁMETROS DE PROCESAMIENTO
# ============================================================================

VALIDAR_DATOS = config.getboolean('PROCESAMIENTO', 'validar_datos', fallback=True)
CREAR_BACKUP = config.getboolean('PROCESAMIENTO', 'crear_backup', fallback=True)
BACKUP_ANTES_ACTUALIZAR = CREAR_BACKUP  # Alias para compatibilidad
GENERAR_REPORTES = config.getboolean('PROCESAMIENTO', 'generar_reportes', fallback=True)

# ============================================================================
# MENSAJES DEL SISTEMA
# ============================================================================

MENSAJES = {
    'inicio': f"""
{'='*80}
{SISTEMA['nombre']} v{SISTEMA['version']}
{'='*80}
Entorno: {SISTEMA['entorno']}
""",
    
    'carga_archivos': """
{'='*80}
CARGANDO ARCHIVOS DE ENTRADA
{'='*80}
""",
    
    'procesamiento': """
{'='*80}
PROCESANDO DATOS
{'='*80}
""",
    
    'generacion_reportes': """
{'='*80}
GENERANDO REPORTES
{'='*80}
""",
    
    'finalizacion': """
{'='*80}
PROCESO FINALIZADO
{'='*80}
""",
    
    'error_archivo': "❌ Error al cargar archivo: {archivo}",
    'archivo_cargado': "✓ {registros} registros cargados",
    'procesando': "Procesando datos...",
    'cambios_detectados': "✓ {cambios} cambios detectados",
    'nuevos_detectados': "✓ {nuevos} productos nuevos detectados",
    'inactivos_detectados': "✓ {inactivos} productos inactivos detectados",
    'reporte_generado': "✓ Reporte generado: {archivo}",
    'backup_creado': "✓ Backup creado: {archivo}",
    'maestro_actualizado': "✓ Maestro actualizado correctamente",
    'sin_cambios': "ℹ No se detectaron cambios",
    'error_general': "❌ Error: {error}"
}

# ============================================================================
# TIPOS DE CAMBIOS
# ============================================================================

TIPOS_CAMBIO = {
    'proveedor': 'Cambio de Proveedor',
    'precio': 'Cambio de Precio',
    'nuevo': 'Producto Nuevo',
    'inactivo': 'Producto Inactivo',
    'reactivado': 'Producto Reactivado'
}

# ============================================================================
# ESTADOS DE PRODUCTOS
# ============================================================================

ESTADOS = {
    'activo': 'Activo',
    'inactivo': 'Inactivo',
    'nuevo': 'Nuevo'
}

# ============================================================================
# ALIAS DE COMPATIBILIDAD (para código legacy)
# ============================================================================

# Nombres antiguos de constantes de columnas
COLUMNAS_PROVXART = COLS_PROVXART
COLUMNAS_EXIST = COLS_EXIST
COLUMNAS_PRECIOS = COLS_PRECIOS
COLUMNAS_EXPORTACION = COLS_EXPORTACION
COLUMNAS_MAESTRO = COLS_MAESTRO
CAMPOS_MAESTRO = COLS_MAESTRO  # Alias adicional

# Alias para filtro de proveedores (usado en cargador_datos.py:cargar_proveedores)
COLUMNAS_PROVEEDORES = COLUMNAS_PROVEEDORES_FILTRO

# Lista de columnas de proveedores (para iterar sobre los 5 proveedores)
COLUMNAS_PROVEEDORES_LISTA = [
    ('proveedor_1', 'importe_1'),
    ('proveedor_2', 'importe_2'),
    ('proveedor_3', 'importe_3'),
    ('proveedor_4', 'importe_4'),
    ('proveedor_5', 'importe_5')
]

# Número máximo de proveedores por producto
NUM_PROVEEDORES = 5

# ============================================================================
# PREFIJOS Y NOMBRES DE REPORTES
# ============================================================================

PREFIJOS_REPORTES = {
    'cambios': 'reporte_cambios_',
    'nuevos': 'reporte_nuevos_',
    'altas': 'reporte_altas_',  # Alias de nuevos
    'inactivos': 'reporte_inactivos_',
    'bajas': 'reporte_bajas_',  # Alias de inactivos
    'resumen': 'resumen_proceso_',
    'maestro': 'ProductoProveedor_actualizado_',
    'proveedores': 'lista_proveedores_'
}
