#!/usr/bin/env python3
"""
Módulo Detector de Cambios
Responsable de detectar Altas, Bajas y Modificaciones (ABM)
"""

import pandas as pd
from config.constantes import CAMPOS_MAESTRO, COLUMNAS_PROVXART
from utils.limpieza_datos import normalizar_texto


class DetectorCambios:
    """Detecta cambios entre el maestro y los datos de ProvXArt"""
    
    def __init__(self, df_maestro, df_provxart, logger):
        """
        Inicializa el detector de cambios
        
        Args:
            df_maestro: DataFrame del maestro ProductoProveedor
            df_provxart: DataFrame de ProvXArt procesado
            logger: Logger del sistema
        """
        self.df_maestro = df_maestro
        self.df_provxart = df_provxart
        self.logger = logger
        
        # Resultados de detección
        self.altas = None
        self.cambios_nombre = None
        self.bajas = None
        
        # Métricas
        self.metricas = {
            'altas_detectadas': 0,
            'cambios_nombre_detectados': 0,
            'bajas_detectadas': 0,
        }
    
    def detectar_altas(self, proveedores_internacionales=None):
        """
        Detecta nuevas combinaciones producto-proveedor (ALTAS)
        
        Detecta combinaciones que están en ProvXArt pero NO en el maestro
        SOLO para proveedores internacionales
        
        Args:
            proveedores_internacionales: Lista de códigos de proveedores del exterior
                                        Si es None, se obtiene del maestro
        
        Returns:
            pd.DataFrame: DataFrame con las altas detectadas
        """
        self.logger.info("Detectando ALTAS de producto+proveedor...")
        
        # Obtener lista de proveedores internacionales
        if proveedores_internacionales is None:
            # Extraer del maestro los proveedores únicos
            campo_proveedor = CAMPOS_MAESTRO['id_proveedor']
            proveedores_internacionales = self.df_maestro[campo_proveedor].unique()
            proveedores_internacionales = [p for p in proveedores_internacionales if pd.notna(p)]
            
            self.logger.info(f"  ℹ {len(proveedores_internacionales)} proveedores internacionales en maestro")
        
        # Filtrar ProvXArt solo por proveedores internacionales
        df_provxart_internacional = self.df_provxart[
            self.df_provxart['id_proveedor'].isin(proveedores_internacionales)
        ].copy()
        
        self.logger.info(f"  ℹ {len(df_provxart_internacional)} combinaciones de proveedores internacionales en ProvXArt")
        
        # Filtrar solo registros válidos (con id_ProductoProveedor)
        df_provxart_valido = df_provxart_internacional[
            df_provxart_internacional['id_ProductoProveedor'].notna()
        ].copy()
        
        # Comparar con maestro
        campo_id = CAMPOS_MAESTRO['id']
        
        altas = df_provxart_valido[
            ~df_provxart_valido['id_ProductoProveedor'].isin(
                self.df_maestro[campo_id]
            )
        ].copy()
        
        self.logger.info(f"  ✓ {len(altas)} nuevas combinaciones detectadas (solo proveedores internacionales)")
        
        self.altas = altas
        self.metricas['altas_detectadas'] = len(altas)
        
        return altas
    
    def detectar_cambios_nombre(self):
        """
        Detecta cambios en las descripciones de productos
        
        Compara la descripción en ProvXArt vs la descripción en el maestro
        para los registros que existen en ambos
        
        Returns:
            pd.DataFrame: DataFrame con los cambios detectados
        """
        self.logger.info("Detectando CAMBIOS DE NOMBRE...")
        
        # Filtrar solo registros válidos de ProvXArt
        df_provxart_valido = self.df_provxart[
            self.df_provxart['id_ProductoProveedor'].notna()
        ].copy()
        
        # Hacer merge por id_ProductoProveedor
        campo_id = CAMPOS_MAESTRO['id']
        campo_descripcion = CAMPOS_MAESTRO['descripcion']
        
        comparacion = df_provxart_valido.merge(
            self.df_maestro[[campo_id, campo_descripcion]],
            on='id_ProductoProveedor',
            how='inner'
        )
        
        # Detectar diferencias en descripción (normalizar para comparar)
        comparacion['descripcion_provxart_norm'] = comparacion[
            COLUMNAS_PROVXART['descripcion']
        ].apply(normalizar_texto)
        
        comparacion['descripcion_maestro_norm'] = comparacion[
            campo_descripcion
        ].apply(normalizar_texto)
        
        comparacion['descripcion_diferente'] = (
            comparacion['descripcion_provxart_norm'] != 
            comparacion['descripcion_maestro_norm']
        )
        
        # Filtrar solo los que tienen diferencias
        cambios = comparacion[comparacion['descripcion_diferente']].copy()
        
        self.logger.info(f"  ✓ {len(cambios)} cambios de nombre detectados")
        
        self.cambios_nombre = cambios
        self.metricas['cambios_nombre_detectados'] = len(cambios)
        
        return cambios
    
    def detectar_bajas(self):
        """
        Detecta productos dados de baja (BAJAS)
        
        Detecta combinaciones que están en el maestro pero NO en ProvXArt
        
        NOTA: Este método está implementado pero no se usa actualmente
        porque puede haber falsos positivos (productos que siguen existiendo
        pero no aparecen en la exportación de Gecom por algún motivo)
        
        Returns:
            pd.DataFrame: DataFrame con las bajas detectadas
        """
        self.logger.info("Detectando BAJAS de producto+proveedor...")
        
        # Filtrar solo registros válidos de ProvXArt
        df_provxart_valido = self.df_provxart[
            self.df_provxart['id_ProductoProveedor'].notna()
        ].copy()
        
        # Comparar maestro vs ProvXArt (inverso a altas)
        campo_id = CAMPOS_MAESTRO['id']
        
        bajas = self.df_maestro[
            ~self.df_maestro[campo_id].isin(
                df_provxart_valido['id_ProductoProveedor']
            )
        ].copy()
        
        self.logger.info(f"  ✓ {len(bajas)} posibles bajas detectadas")
        self.logger.warning(
            "  ⚠ Revisar manualmente - pueden ser falsos positivos"
        )
        
        self.bajas = bajas
        self.metricas['bajas_detectadas'] = len(bajas)
        
        return bajas
    
    def detectar_todos(self):
        """
        Ejecuta todas las detecciones de cambios
        
        Returns:
            dict: Diccionario con todos los resultados
        """
        self.logger.info("=" * 80)
        self.logger.info("DETECCIÓN DE CAMBIOS (ABM)")
        self.logger.info("=" * 80)
        self.logger.info("")
        
        # Detectar altas
        self.detectar_altas()
        self.logger.info("")
        
        # Detectar cambios de nombre
        self.detectar_cambios_nombre()
        self.logger.info("")
        
        # Bajas (opcional, comentado por defecto)
        # self.detectar_bajas()
        # self.logger.info("")
        
        return {
            'altas': self.altas,
            'cambios_nombre': self.cambios_nombre,
            'bajas': self.bajas,
        }
    
    def get_resultados(self):
        """
        Retorna todos los resultados de la detección
        
        Returns:
            dict: Diccionario con DataFrames de altas, cambios y bajas
        """
        return {
            'altas': self.altas,
            'cambios_nombre': self.cambios_nombre,
            'bajas': self.bajas,
        }
    
    def get_metricas(self):
        """
        Retorna las métricas de detección
        
        Returns:
            dict: Diccionario con métricas
        """
        return self.metricas


if __name__ == "__main__":
    # Test del módulo
    from config.rutas import get_rutas
    from utils.logger import get_logger
    from core.cargador_datos import CargadorDatos
    from core.procesador_maestro import ProcesadorMaestro
    
    rutas = get_rutas()
    logger = get_logger('TestDetector')
    
    # Cargar datos
    cargador = CargadorDatos(rutas, logger)
    datos = cargador.cargar_todos()
    
    # Cargar maestro
    procesador = ProcesadorMaestro(rutas, logger)
    procesador.cargar_maestro()
    
    # Detectar cambios
    detector = DetectorCambios(
        procesador.get_maestro(),
        datos['provxart'],
        logger
    )
    
    try:
        resultados = detector.detectar_todos()
        
        print("\n✅ Detección completada exitosamente")
        print("\nMétricas:")
        for key, value in detector.get_metricas().items():
            print(f"  {key}: {value}")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
