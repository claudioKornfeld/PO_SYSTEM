#!/usr/bin/env python3
"""
Módulo Procesador del Maestro
Responsable de cargar, actualizar y guardar el maestro ProductoProveedor.

FUENTE DE VERDAD: tbl_ProductoProveedor en Access (PO_Database_dev.accdb)
El archivo Excel ya NO es la fuente. Se genera solo como reporte de control.

Flujo:
    1. cargar_maestro_desde_access(db) → lee tbl_ProductoProveedor → self.df_maestro
    2. actualizar_existencias(df_exist)  → modifica self.df_maestro en memoria
    3. actualizar_precios(df_97, df_98)  → modifica self.df_maestro en memoria
    4. volcar_a_access(db)              → UPSERT de vuelta en tbl_ProductoProveedor
    5. guardar_reporte_excel()          → Excel de control (opcional, solo lectura)
"""

import pandas as pd
from datetime import datetime
from pathlib import Path
from config.constantes import CAMPOS_MAESTRO, PREFIJOS_REPORTES
from utils.limpieza_datos import limpiar_codigo


class ProcesadorMaestro:
    """
    Procesa y actualiza el maestro ProductoProveedor.

    La fuente de verdad es Access (tbl_ProductoProveedor).
    El Excel que se genera al final es solo un reporte de auditoría/control.
    """

    def __init__(self, rutas, logger):
        self.rutas    = rutas
        self.logger   = logger
        self.df_maestro = None
        self.metricas = {
            'existencias_actualizadas': 0,
            'precios_actualizados':     0,
        }

    # ------------------------------------------------------------------ #
    # CARGA DESDE ACCESS  (método principal — reemplaza cargar_maestro())
    # ------------------------------------------------------------------ #

    def cargar_maestro_desde_access(self, db):
        """
        Carga el maestro desde tbl_ProductoProveedor en Access.

        Args:
            db: AccessConnector ya conectado (dentro de un 'with' o conectado manualmente)

        Returns:
            pd.DataFrame: maestro completo
        """
        self.logger.info("Cargando maestro desde Access (tbl_ProductoProveedor)...")

        try:
            self.df_maestro = db.leer_maestro()
            self.logger.info(f"  ✓ {len(self.df_maestro)} registros cargados desde Access")
            return self.df_maestro

        except Exception as e:
            self.logger.error(f"  ❌ Error al cargar maestro desde Access: {e}")
            raise

    # ------------------------------------------------------------------ #
    # CARGA DESDE EXCEL  (método de respaldo — por si Access no disponible)
    # ------------------------------------------------------------------ #

    def cargar_maestro(self):
        """
        [RESPALDO] Carga el maestro desde el Excel.
        Usar solo si Access no está disponible.
        En operación normal usar cargar_maestro_desde_access(db).
        """
        archivo = self.rutas.maestro_principal

        self.logger.warning("⚠ Cargando maestro desde Excel (modo respaldo).")
        self.logger.warning("  En operación normal el maestro se lee desde Access.")

        try:
            self.df_maestro = pd.read_excel(archivo)
            self.logger.info(f"  ✓ {len(self.df_maestro)} registros cargados desde Excel")
            return self.df_maestro

        except FileNotFoundError:
            self.logger.error(f"  ❌ Archivo maestro no encontrado: {archivo}")
            raise
        except Exception as e:
            self.logger.error(f"  ❌ Error al cargar maestro desde Excel: {e}")
            raise

    # ------------------------------------------------------------------ #
    # ACTUALIZACIÓN EN MEMORIA (sin cambios respecto a la versión anterior)
    # ------------------------------------------------------------------ #

    def actualizar_existencias(self, df_exist):
        """
        Actualiza las existencias en el maestro (en memoria) desde exist.csv.

        Args:
            df_exist: DataFrame con existencias procesadas por CargadorDatos

        Returns:
            int: Número de registros actualizados
        """
        self.logger.info("Actualizando existencias desde exist.csv...")

        if self.df_maestro is None:
            raise ValueError("Maestro no cargado. Ejecutar cargar_maestro_desde_access() primero.")

        actualizaciones  = 0
        campo_existencia = CAMPOS_MAESTRO['existencia']   # 'exist_Lilis'
        campo_codigo     = CAMPOS_MAESTRO['codigo']       # 'codigo_articulo'

        for idx, row in self.df_maestro.iterrows():
            codigo = limpiar_codigo(row[campo_codigo])
            existe_dato = df_exist[df_exist['Código_limpio'] == codigo]

            if len(existe_dato) > 0:
                nueva_existencia = existe_dato.iloc[0]['Existencia_limpia']
                if pd.notna(nueva_existencia):
                    self.df_maestro.at[idx, campo_existencia] = nueva_existencia
                    actualizaciones += 1

        self.logger.info(f"  ✓ {actualizaciones} registros actualizados")
        self.metricas['existencias_actualizadas'] = actualizaciones
        return actualizaciones

    def actualizar_precios(self, df_precios97, df_precios98):
        """
        Actualiza los precios en el maestro (en memoria) desde precios97.csv y precios98.csv.

        Args:
            df_precios97: DataFrame con precios de lista 97
            df_precios98: DataFrame con precios de lista 98

        Returns:
            int: Número de registros actualizados
        """
        self.logger.info("Actualizando precios desde precios97.csv y precios98.csv...")

        if self.df_maestro is None:
            raise ValueError("Maestro no cargado. Ejecutar cargar_maestro_desde_access() primero.")

        df_precios_combinado = pd.concat([
            df_precios97[['codigo_limpio', 'precio_limpio']],
            df_precios98[['codigo_limpio', 'precio_limpio']],
        ])
        # Duplicados: se queda con el último (precios98 tiene prioridad)
        df_precios_combinado = df_precios_combinado.drop_duplicates(
            subset=['codigo_limpio'], keep='last'
        )

        actualizaciones = 0
        campo_precio    = CAMPOS_MAESTRO['precio']   # 'ultimo_Precio'
        campo_codigo    = CAMPOS_MAESTRO['codigo']   # 'codigo_articulo'

        for idx, row in self.df_maestro.iterrows():
            codigo = limpiar_codigo(row[campo_codigo])
            precio_dato = df_precios_combinado[df_precios_combinado['codigo_limpio'] == codigo]

            if len(precio_dato) > 0:
                nuevo_precio = precio_dato.iloc[0]['precio_limpio']
                if pd.notna(nuevo_precio):
                    self.df_maestro.at[idx, campo_precio] = nuevo_precio
                    actualizaciones += 1

        self.logger.info(f"  ✓ {actualizaciones} registros actualizados")
        self.metricas['precios_actualizados'] = actualizaciones
        return actualizaciones

    # ------------------------------------------------------------------ #
    # VOLCADO A ACCESS  (nuevo — escribe el resultado de vuelta en la BD)
    # ------------------------------------------------------------------ #

    def volcar_a_access(self, db):
        """
        Vuelca el maestro actualizado (en memoria) a tbl_ProductoProveedor en Access.

        Estrategia UPSERT:
          - Registros existentes → UPDATE de exist_Lilis y ultimo_Precio
          - Registros nuevos     → INSERT completo
          - Registros que ya no existen en el CSV → SE DEJAN como están
            (nunca se borran registros del maestro automáticamente)

        Args:
            db: AccessConnector ya conectado

        Returns:
            dict: {'actualizados': N, 'insertados': N, 'errores': N}
        """
        if self.df_maestro is None:
            raise ValueError("Maestro no disponible. Ejecutar cargar + actualizar primero.")

        self.logger.info("Volcando maestro actualizado → Access (tbl_ProductoProveedor)...")

        metricas = db.sincronizar_maestro(self.df_maestro)

        self.logger.info(
            f"  ✓ Volcado completo: "
            f"{metricas['actualizados']} actualizados, "
            f"{metricas['insertados']} insertados, "
            f"{metricas['errores']} errores"
        )
        return metricas

    # ------------------------------------------------------------------ #
    # REPORTE EXCEL  (ya no es la fuente — solo reporte de control)
    # ------------------------------------------------------------------ #

    def guardar_reporte_excel(self):
        """
        Genera un Excel de control con el estado actualizado del maestro.
        Este archivo es SOLO para revisión/auditoría humana.
        La fuente de verdad es Access.

        Returns:
            Path: Ruta del Excel generado
        """
        if self.df_maestro is None:
            raise ValueError("Maestro no disponible.")

        timestamp     = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_archivo = f"{PREFIJOS_REPORTES['maestro']}{timestamp}.xlsx"
        archivo_salida = self.rutas.get_archivo_salida(nombre_archivo)

        self.logger.info("Generando Excel de control del maestro...")

        try:
            self.df_maestro.to_excel(archivo_salida, index=False)
            self.logger.info(f"  ✓ Excel de control guardado en: {archivo_salida.name}")
            return archivo_salida

        except Exception as e:
            self.logger.error(f"  ❌ Error al guardar Excel de control: {e}")
            raise

    # Alias para compatibilidad con código existente que llame a guardar_maestro_actualizado()
    def guardar_maestro_actualizado(self):
        """Alias de guardar_reporte_excel() para compatibilidad."""
        return self.guardar_reporte_excel()

    # ------------------------------------------------------------------ #
    # BACKUP  (sigue siendo útil pero ahora apunta a Access)
    # ------------------------------------------------------------------ #

    def crear_backup(self):
        """
        Crea una copia de seguridad del Excel maestro (si existe).
        En el nuevo flujo el backup más importante es el de la BD Access,
        pero mantenemos este por si el archivo Excel existe como referencia.

        Returns:
            Path | None: Ruta del backup o None si no aplica
        """
        from config.constantes import BACKUP_ANTES_ACTUALIZAR

        if not BACKUP_ANTES_ACTUALIZAR:
            self.logger.info("  ℹ Backup deshabilitado en configuración")
            return None

        archivo_fuente = self.rutas.maestro_principal
        if not archivo_fuente.exists():
            self.logger.info("  ℹ Excel maestro no existe, no se crea backup de Excel")
            return None

        timestamp    = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_backup = f"ProductoProveedor_backup_{timestamp}.xlsx"
        archivo_backup = self.rutas.backups_maestros / nombre_backup

        self.logger.info("Creando backup del Excel maestro (referencia histórica)...")

        try:
            import shutil
            shutil.copy2(archivo_fuente, archivo_backup)
            self.logger.info(f"  ✓ Backup creado: {archivo_backup.name}")
            return archivo_backup

        except Exception as e:
            self.logger.warning(f"  ⚠ No se pudo crear backup de Excel: {e}")
            return None

    # ------------------------------------------------------------------ #
    # GETTERS
    # ------------------------------------------------------------------ #

    def get_maestro(self):
        """Retorna el DataFrame del maestro en memoria."""
        return self.df_maestro

    def get_metricas(self):
        """Retorna métricas de actualización."""
        return self.metricas


# ============================================================================
# TEST DEL MÓDULO
# ============================================================================

if __name__ == "__main__":
    from config.rutas import get_rutas
    from utils.logger import get_logger
    from utils.access_connector import AccessConnector, inicializar_base_datos
    from core.cargador_datos import CargadorDatos

    rutas  = get_rutas()
    logger = get_logger('TestProcesador')

    # Cargar CSVs
    cargador = CargadorDatos(rutas, logger)
    datos    = cargador.cargar_todos()

    procesador = ProcesadorMaestro(rutas, logger)

    try:
        with AccessConnector(rutas, logger) as db:

            # 1. Leer maestro desde Access
            procesador.cargar_maestro_desde_access(db)

            # 2. Actualizar en memoria
            procesador.actualizar_existencias(datos['existencias'])
            procesador.actualizar_precios(datos['precios_97'], datos['precios_98'])

            # 3. Volcar resultado a Access
            metricas_access = procesador.volcar_a_access(db)

        # 4. Generar Excel de control (fuera del context manager)
        procesador.guardar_reporte_excel()

        print("\n✅ Maestro procesado y volcado a Access exitosamente")
        print("\nMétricas de procesamiento:")
        for k, v in procesador.get_metricas().items():
            print(f"  {k}: {v}")
        print("\nMétricas de volcado a Access:")
        for k, v in metricas_access.items():
            print(f"  {k}: {v}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
