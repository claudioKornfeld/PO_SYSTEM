#!/usr/bin/env python3
"""
Módulo Cargador de Datos
Responsable de cargar y limpiar todos los archivos de entrada desde Gecom
"""

import pandas as pd
from pathlib import Path
from config.constantes import (
    ARCHIVOS_ENTRADA, CSV_ENCODING, CSV_DELIMITER,
    COLUMNAS_PROVXART, COLUMNAS_EXIST, COLUMNAS_PROVEEDORES
)
from utils.limpieza_datos import (
    limpiar_codigo, limpiar_precio, limpiar_existencia,
    crear_id_producto_proveedor
)


class CargadorDatos:
    """Carga y procesa archivos de entrada desde Gecom"""
    
    def __init__(self, rutas, logger):
        """
        Inicializa el cargador de datos
        
        Args:
            rutas: Instancia de GestorRutas
            logger: Logger del sistema
        """
        self.rutas = rutas
        self.logger = logger
        
        # DataFrames cargados
        self.df_provxart = None
        self.df_exist = None
        self.df_precios97 = None
        self.df_precios98 = None
        self.df_proveedores = None
    
    def cargar_provxart(self):
        """
        Carga y procesa archivo ProvXArt.csv
        
        Expande cada fila en hasta 5 filas (una por cada proveedor Pro.1 a Pro.5)
        creando id_ProductoProveedor para cada combinación
        
        Returns:
            pd.DataFrame: DataFrame procesado con id_ProductoProveedor
        """
        archivo = self.rutas.get_archivo_entrada(ARCHIVOS_ENTRADA['provxart'])
        
        self.logger.info(f"Cargando {archivo.name}...")
        
        try:
            # Cargar CSV
            df = pd.read_csv(archivo, encoding=CSV_ENCODING, delimiter=CSV_DELIMITER)
            
            self.logger.info(f"  ✓ {len(df)} registros cargados")
            
            # Procesar datos
            self.logger.info("  Procesando datos...")
            
            # Limpiar códigos
            df['Código_limpio'] = df[COLUMNAS_PROVXART['codigo']].apply(limpiar_codigo)
            
            # Expandir cada registro en hasta 5 filas (una por cada proveedor)
            registros_expandidos = []
            
            for _, row in df.iterrows():
                codigo_limpio = row['Código_limpio']
                
                # Iterar sobre los 5 proveedores posibles
                for i in range(1, 6):
                    col_proveedor = f'Pro.{i}'
                    
                    # Solo procesar si el proveedor existe y no es nulo
                    if col_proveedor in df.columns and pd.notna(row[col_proveedor]):
                        id_proveedor = row[col_proveedor]
                        
                        # Crear id_ProductoProveedor
                        id_prod_prov = crear_id_producto_proveedor(codigo_limpio, id_proveedor)
                        
                        if id_prod_prov:
                            # Crear nuevo registro con los datos relevantes
                            registro = {
                                'Código': row[COLUMNAS_PROVXART['codigo']],
                                'Descripción': row[COLUMNAS_PROVXART['descripcion']],
                                'Código_limpio': codigo_limpio,
                                'id_proveedor': id_proveedor,
                                'id_ProductoProveedor': id_prod_prov,
                                'num_proveedor': i  # Para saber si es Pro.1, Pro.2, etc.
                            }
                            registros_expandidos.append(registro)
            
            # Crear DataFrame expandido
            df_expandido = pd.DataFrame(registros_expandidos)
            
            self.logger.info(f"  ✓ {len(df_expandido)} combinaciones producto-proveedor creadas")
            
            self.df_provxart = df_expandido
            return df_expandido
        
        except FileNotFoundError:
            self.logger.error(f"  ❌ Archivo no encontrado: {archivo}")
            raise
        except Exception as e:
            self.logger.error(f"  ❌ Error al cargar {archivo.name}: {e}")
            raise
    
    def cargar_existencias(self):
        """
        Carga y procesa archivo exist.csv
        
        Returns:
            pd.DataFrame: DataFrame procesado con existencias limpias
        """
        archivo = self.rutas.get_archivo_entrada(ARCHIVOS_ENTRADA['existencias'])
        
        self.logger.info(f"Cargando {archivo.name}...")
        
        try:
            # Cargar CSV
            df = pd.read_csv(archivo, encoding=CSV_ENCODING, delimiter=CSV_DELIMITER)
            df.columns = df.columns.str.strip()  # Eliminar espacios extra en encabezados
            
            self.logger.info(f"  ✓ {len(df)} registros cargados")
            
            # Procesar datos
            self.logger.info("  Procesando datos...")
            
            # Filtrar registros con código = 0
            df = df[df[COLUMNAS_EXIST['codigo']] != 0].copy()
            
            # Limpiar códigos (el código real está en columna '  Artículo  ')
            df['Código_limpio'] = df[COLUMNAS_EXIST['articulo']].apply(limpiar_codigo)
            
            # Limpiar existencias
            df['Existencia_limpia'] = df[COLUMNAS_EXIST['existencia']].apply(limpiar_existencia)
            
            # Contar registros válidos
            registros_validos = df['Existencia_limpia'].notna().sum()
            self.logger.info(f"  ✓ {registros_validos} registros con existencias válidas")
            
            self.df_exist = df
            return df
        
        except FileNotFoundError:
            self.logger.error(f"  ❌ Archivo no encontrado: {archivo}")
            raise
        except Exception as e:
            self.logger.error(f"  ❌ Error al cargar {archivo.name}: {e}")
            raise
    
    def cargar_precios_97(self):
        """
        Carga y procesa archivo precios97.csv
        
        Returns:
            pd.DataFrame: DataFrame procesado con precios limpios
        """
        archivo = self.rutas.get_archivo_entrada(ARCHIVOS_ENTRADA['precios_97'])
        
        self.logger.info(f"Cargando {archivo.name}...")
        
        try:
            # Cargar CSV sin headers
            df = pd.read_csv(archivo, encoding=CSV_ENCODING, delimiter=CSV_DELIMITER, header=None)
            
            self.logger.info(f"  ✓ {len(df)} registros cargados")
            
            # Procesar datos
            self.logger.info("  Procesando datos...")
            
            # Detectar número de columnas y asignar nombres dinámicamente
            num_cols = len(df.columns)
            self.logger.info(f"  Columnas detectadas: {num_cols}")
            
            # Asignar nombres base conocidos
            nombres_base = ['codigo', 'descripcion', 'col2', 'uni', 'col4', 
                          'precio_base', 'col6', 'col7', 'precio_final']
            
            # Agregar columnas extras si existen
            nombres_columnas = nombres_base[:num_cols]
            for i in range(len(nombres_columnas), num_cols):
                nombres_columnas.append(f'col{i}')
            
            df.columns = nombres_columnas
            
            # Limpiar códigos (primera columna)
            df['codigo_limpio'] = df[df.columns[0]].apply(limpiar_codigo)
            
            # Limpiar precios (última columna o precio_final si existe)
            if 'precio_final' in df.columns:
                df['precio_limpio'] = df['precio_final'].apply(limpiar_precio)
            else:
                # Usar la última columna numérica como precio
                df['precio_limpio'] = df[df.columns[-1]].apply(limpiar_precio)
            
            # Contar registros válidos
            registros_validos = df['precio_limpio'].notna().sum()
            self.logger.info(f"  ✓ {registros_validos} registros con precios válidos")
            
            self.df_precios97 = df
            return df
        
        except FileNotFoundError:
            self.logger.error(f"  ❌ Archivo no encontrado: {archivo}")
            raise
        except Exception as e:
            self.logger.error(f"  ❌ Error al cargar {archivo.name}: {e}")
            raise
    
    def cargar_precios_98(self):
        """
        Carga y procesa archivo precios98.csv
        
        Returns:
            pd.DataFrame: DataFrame procesado con precios limpios
        """
        archivo = self.rutas.get_archivo_entrada(ARCHIVOS_ENTRADA['precios_98'])
        
        self.logger.info(f"Cargando {archivo.name}...")
        
        try:
            # Cargar CSV sin headers
            df = pd.read_csv(archivo, encoding=CSV_ENCODING, delimiter=CSV_DELIMITER, header=None)
            
            self.logger.info(f"  ✓ {len(df)} registros cargados")
            
            # Procesar datos
            self.logger.info("  Procesando datos...")
            
            # Detectar número de columnas y asignar nombres dinámicamente
            num_cols = len(df.columns)
            self.logger.info(f"  Columnas detectadas: {num_cols}")
            
            # Asignar nombres base conocidos
            nombres_base = ['codigo', 'descripcion', 'col2', 'uni', 'col4', 
                          'precio_base', 'col6', 'col7', 'precio_final']
            
            # Agregar columnas extras si existen
            nombres_columnas = nombres_base[:num_cols]
            for i in range(len(nombres_columnas), num_cols):
                nombres_columnas.append(f'col{i}')
            
            df.columns = nombres_columnas
            
            # Limpiar códigos (primera columna)
            df['codigo_limpio'] = df[df.columns[0]].apply(limpiar_codigo)
            
            # Limpiar precios (última columna o precio_final si existe)
            if 'precio_final' in df.columns:
                df['precio_limpio'] = df['precio_final'].apply(limpiar_precio)
            else:
                # Usar la última columna numérica como precio
                df['precio_limpio'] = df[df.columns[-1]].apply(limpiar_precio)
            
            # Contar registros válidos
            registros_validos = df['precio_limpio'].notna().sum()
            self.logger.info(f"  ✓ {registros_validos} registros con precios válidos")
            
            self.df_precios98 = df
            return df
        
        except FileNotFoundError:
            self.logger.error(f"  ❌ Archivo no encontrado: {archivo}")
            raise
        except Exception as e:
            self.logger.error(f"  ❌ Error al cargar {archivo.name}: {e}")
            raise
    
    def cargar_proveedores(self):
        """
        Carga y procesa archivo Exportación.csv (proveedores)
        
        Filtra SOLO proveedores INTERNACIONALES:
        - EsProveedor = 'S' (proveedores activos)
        - PA != 1 (país diferente a 1, excluye nacionales)
        
        Returns:
            pd.DataFrame: DataFrame con proveedores internacionales activos
        """
        archivo = self.rutas.get_archivo_entrada(ARCHIVOS_ENTRADA['proveedores'])
        
        self.logger.info(f"Cargando {archivo.name}...")
        
        try:
            # Cargar CSV
            df = pd.read_csv(archivo, encoding=CSV_ENCODING, delimiter=CSV_DELIMITER)
            
            self.logger.info(f"  ✓ {len(df)} registros cargados")
            
            # Filtro 1: Solo proveedores activos (EsProveedor = 'S')
            df_proveedores = df[df[COLUMNAS_PROVEEDORES['es_proveedor']] == 'S'].copy()
            self.logger.info(f"  ✓ {len(df_proveedores)} proveedores activos (nacionales + internacionales)")
            
            # Filtro 2: Solo proveedores INTERNACIONALES (PA != 1)
            # El campo PA puede venir como string o numérico
            df_internacionales = df_proveedores[
                df_proveedores[COLUMNAS_PROVEEDORES['pais']].astype(str) != '1'
            ].copy()
            
            self.logger.info(f"  ✓ {len(df_internacionales)} proveedores INTERNACIONALES (PA != 1)")
            
            # Estadísticas adicionales
            proveedores_nacionales = len(df_proveedores) - len(df_internacionales)
            self.logger.info(f"  ℹ {proveedores_nacionales} proveedores nacionales excluidos (PA = 1)")
            
            self.df_proveedores = df_internacionales
            return df_internacionales
        
        except FileNotFoundError:
            self.logger.error(f"  ❌ Archivo no encontrado: {archivo}")
            raise
        except KeyError as e:
            self.logger.error(f"  ❌ Columna no encontrada en archivo: {e}")
            self.logger.error(f"  ℹ Columnas disponibles: {list(df.columns)}")
            raise
        except Exception as e:
            self.logger.error(f"  ❌ Error al cargar {archivo.name}: {e}")
            raise
    
    def cargar_todos(self):
        """
        Carga todos los archivos de entrada
        
        Returns:
            dict: Diccionario con todos los DataFrames cargados
        """
        self.logger.info("=" * 80)
        self.logger.info("CARGANDO ARCHIVOS DE ENTRADA")
        self.logger.info("=" * 80)
        self.logger.info("")
        
        # Cargar cada archivo
        self.cargar_provxart()
        self.logger.info("")
        
        self.cargar_existencias()
        self.logger.info("")
        
        self.cargar_precios_97()
        self.logger.info("")
        
        self.cargar_precios_98()
        self.logger.info("")
        
        self.cargar_proveedores()
        self.logger.info("")
        
        # Retornar diccionario con todos los datos
        return {
            'provxart': self.df_provxart,
            'existencias': self.df_exist,
            'precios_97': self.df_precios97,
            'precios_98': self.df_precios98,
            'proveedores': self.df_proveedores,
        }
    
    def get_datos(self):
        """
        Retorna todos los DataFrames cargados
        
        Returns:
            dict: Diccionario con todos los DataFrames
        """
        return {
            'provxart': self.df_provxart,
            'existencias': self.df_exist,
            'precios_97': self.df_precios97,
            'precios_98': self.df_precios98,
            'proveedores': self.df_proveedores,
        }


if __name__ == "__main__":
    # Test del módulo
    from config.rutas import get_rutas
    from utils.logger import get_logger
    
    rutas = get_rutas()
    logger = get_logger('TestCargador')
    
    cargador = CargadorDatos(rutas, logger)
    
    try:
        datos = cargador.cargar_todos()
        
        print("\n✅ Todos los archivos cargados exitosamente")
        print("\nResumen:")
        for nombre, df in datos.items():
            if df is not None:
                print(f"  {nombre}: {len(df)} registros")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
