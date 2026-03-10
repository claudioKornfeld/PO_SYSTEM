#!/usr/bin/env python3
"""
Módulo de Gestión de Rutas
Maneja todas las rutas del sistema con soporte para múltiples entornos
"""

import configparser
from pathlib import Path


class GestorRutas:
    """Gestiona las rutas del sistema según el entorno (desarrollo/producción)"""
    
    def __init__(self, environment='desarrollo'):
        """
        Inicializa el gestor de rutas
        
        Args:
            environment: 'desarrollo' o 'produccion'
        """
        self.environment = environment
        
        # Cargar configuración
        self._cargar_configuracion()
        
        # Definir rutas principales
        self._definir_rutas()
    
    def _cargar_configuracion(self):
        """Carga la configuración de rutas desde archivos .ini"""
        config = configparser.ConfigParser()
        
        # Directorio de configuración (3 niveles arriba desde config/)
        config_dir = Path(__file__).parent.parent.parent / '10_CONFIG'
        
        if not config_dir.exists():
            raise FileNotFoundError(f"No se encuentra directorio de configuración: {config_dir}")
        
        # Cargar archivo de rutas según entorno
        if self.environment == 'desarrollo':
            archivo_rutas = config_dir / 'rutas_desarrollo.ini'
        else:
            archivo_rutas = config_dir / 'rutas_produccion.ini'
        
        if not archivo_rutas.exists():
            raise FileNotFoundError(f"No se encuentra archivo de rutas: {archivo_rutas}")
        
        config.read(archivo_rutas, encoding='utf-8')
        
        # Obtener directorio base
        self.base_dir = Path(config.get('RUTAS', 'base_dir'))

        if not self.base_dir.exists():
            raise FileNotFoundError(f"Directorio base no existe: {self.base_dir}")

        # Directorio de archivos Gecom (puede ser Z:\Gc9\ u otra ruta independiente)
        self.gecom_dir = Path(config.get('RUTAS', 'gecom_dir',
                              fallback=str(self.base_dir / '01_ENTRADA' / 'gecom_exports')))

        # Ruta del archivo Access (puede estar en unidad separada)
        self.access_db_path = Path(config.get('RUTAS', 'access_db',
                              fallback=str(self.base_dir / '08_BASE_DATOS' / 'access_db' / 'PO_Database.accdb')))
    
    def _definir_rutas(self):
        """Define todas las rutas del sistema"""
        
        # ==================== ENTRADA ====================
        self.entrada = self.base_dir / '01_ENTRADA'
        self.maestros = self.entrada / 'maestros'
        self.gecom_exports = self.gecom_dir   # apunta a Z:\Gc9\ (o gecom_dir del .ini)
        self.historicos = self.entrada / 'historicos'
        
        # Archivo maestro principal
        self.maestro_principal = self.maestros / 'ProductoProveedor.xlsx'
        
        # ==================== SALIDA ====================
        self.salida = self.base_dir / '02_SALIDA'
        self.reportes = self.salida / 'reportes'
        self.reportes_altas = self.reportes / 'altas'
        self.reportes_cambios = self.reportes / 'cambios'
        self.reportes_bajas = self.reportes / 'bajas'
        self.po_generadas = self.salida / 'po_generadas'
        self.po_pdf = self.po_generadas / 'pdf'
        self.po_excel = self.po_generadas / 'excel'
        self.logs_proceso = self.salida / 'logs_proceso'
        
        # ==================== SCRIPTS ====================
        self.scripts = self.base_dir / '03_SCRIPTS'
        self.core = self.scripts / 'core'
        self.utils = self.scripts / 'utils'
        self.config = self.scripts / 'config'
        
        # ==================== LOGS ====================
        self.logs = self.base_dir / '04_LOGS'
        self.logs_diarios = self.logs / 'diarios'
        self.logs_errores = self.logs / 'errores'
        self.logs_auditoria = self.logs / 'auditoria'
        
        # ==================== BACKUPS ====================
        self.backups = self.base_dir / '05_BACKUPS'
        self.backups_maestros = self.backups / 'maestros'
        self.backups_bd = self.backups / 'base_datos'
        
        # ==================== DOCUMENTACIÓN ====================
        self.documentacion = self.base_dir / '06_DOCUMENTACION'
        self.doc_tecnica = self.documentacion / 'tecnica'
        self.doc_usuario = self.documentacion / 'usuario'
        self.doc_procedimientos = self.documentacion / 'procedimientos'
        
        # ==================== TEMPLATES ====================
        self.templates = self.base_dir / '07_TEMPLATES'
        self.templates_po_pdf = self.templates / 'po_pdf'
        self.templates_excel = self.templates / 'excel_reportes'
        
        # ==================== BASE DE DATOS ====================
        self.base_datos = self.base_dir / '08_BASE_DATOS'
        self.access_db = self.base_datos / 'access_db'
        self.scripts_sql = self.base_datos / 'scripts_sql'
        
        # ==================== DESARROLLO ====================
        self.desarrollo = self.base_dir / '09_DESARROLLO'
        self.testing = self.desarrollo / 'testing'
        self.scripts_prueba = self.desarrollo / 'scripts_prueba'
        
        # ==================== CONFIG ====================
        self.config_dir = self.base_dir / '10_CONFIG'
    
    def crear_directorios(self):
        """Crea todos los directorios necesarios si no existen"""
        directorios = [
            # Entrada
            self.entrada, self.maestros, self.gecom_exports, self.historicos,
            
            # Salida
            self.salida, self.reportes, self.reportes_altas, 
            self.reportes_cambios, self.reportes_bajas,
            self.po_generadas, self.po_pdf, self.po_excel, self.logs_proceso,
            
            # Logs
            self.logs, self.logs_diarios, self.logs_errores, self.logs_auditoria,
            
            # Backups
            self.backups, self.backups_maestros, self.backups_bd,
            
            # Documentación
            self.documentacion, self.doc_tecnica, self.doc_usuario, 
            self.doc_procedimientos,
            
            # Templates
            self.templates, self.templates_po_pdf, self.templates_excel,
            
            # Base de datos
            self.base_datos, self.access_db, self.scripts_sql,
            
            # Desarrollo
            self.desarrollo, self.testing, self.scripts_prueba,
        ]
        
        for directorio in directorios:
            directorio.mkdir(parents=True, exist_ok=True)
    
    def get_archivo_entrada(self, nombre_archivo):
        """
        Obtiene la ruta completa de un archivo de entrada.
        Busca el archivo de forma case-insensitive dentro de gecom_dir,
        ya que el operador puede exportar con mayúsculas o minúsculas.

        Args:
            nombre_archivo: Nombre esperado del archivo (ej: "ProvXArt.csv")

        Returns:
            Path: Ruta real encontrada, o la ruta nominal si no existe
        """
        directorio = self.gecom_exports
        nombre_lower = nombre_archivo.lower()
        try:
            for archivo in directorio.iterdir():
                if archivo.name.lower() == nombre_lower:
                    return archivo
        except (FileNotFoundError, PermissionError):
            pass
        # Si no se encontró, devolver la ruta nominal (el verificador informará el error)
        return directorio / nombre_archivo
    
    def get_archivo_salida(self, nombre_archivo):
        """
        Obtiene la ruta completa de un archivo de salida
        
        Args:
            nombre_archivo: Nombre del archivo a crear en salida/
        
        Returns:
            Path: Ruta completa al archivo
        """
        return self.salida / nombre_archivo
    
    def verificar_archivos_entrada(self):
        """
        Verifica que existan todos los archivos de entrada necesarios
        
        Returns:
            list: Lista de archivos faltantes (vacía si están todos)
        """
        from config.constantes import ARCHIVOS_ENTRADA
        
        archivos_faltantes = []
        
        for key, nombre_archivo in ARCHIVOS_ENTRADA.items():
            archivo = self.get_archivo_entrada(nombre_archivo)
            if not archivo.exists():
                archivos_faltantes.append(nombre_archivo)
        
        return archivos_faltantes
    
    def __str__(self):
        """Representación en string del gestor"""
        return f"GestorRutas(environment={self.environment}, base_dir={self.base_dir})"


# Instancia global del gestor de rutas
_gestor_rutas = None


def get_rutas(environment=None):
    """
    Obtiene la instancia del gestor de rutas
    
    Args:
        environment: Si se especifica, fuerza el entorno
    
    Returns:
        GestorRutas: Instancia del gestor
    """
    global _gestor_rutas
    
    if _gestor_rutas is None or environment is not None:
        # Si no se especifica entorno, leer de config.ini
        if environment is None:
            config = configparser.ConfigParser()
            config_file = Path(__file__).parent.parent.parent / '10_CONFIG' / 'config.ini'
            config.read(config_file, encoding='utf-8')
            environment = config.get('RUTAS', 'environment', fallback='desarrollo')
        
        _gestor_rutas = GestorRutas(environment)
    
    return _gestor_rutas


if __name__ == "__main__":
    # Test del módulo
    print("Probando gestor de rutas...")
    print()
    
    try:
        rutas = get_rutas()
        
        print(f"Entorno: {rutas.environment}")
        print(f"Directorio base: {rutas.base_dir}")
        print()
        
        print("Rutas principales:")
        print(f"  Entrada:      {rutas.entrada}")
        print(f"  Salida:       {rutas.salida}")
        print(f"  Scripts:      {rutas.scripts}")
        print(f"  Logs:         {rutas.logs}")
        print(f"  Backups:      {rutas.backups}")
        print()
        
        print("Archivos clave:")
        print(f"  Maestro:      {rutas.maestro_principal}")
        print()
        
        print("Verificando archivos de entrada...")
        faltantes = rutas.verificar_archivos_entrada()
        
        if faltantes:
            print(f"  ⚠️  Archivos faltantes: {len(faltantes)}")
            for archivo in faltantes:
                print(f"    - {archivo}")
        else:
            print("  ✅ Todos los archivos de entrada existen")
        
        print()
        print("✅ Gestor de rutas funcionando correctamente")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
