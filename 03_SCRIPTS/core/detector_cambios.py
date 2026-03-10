#!/usr/bin/env python3
"""
Módulo Detector de Cambios
Responsable de detectar Altas, Bajas y Modificaciones (ABM)

CORRECCIÓN v2.2:
    detectar_altas() ahora recibe la lista de proveedores internacionales
    desde tbl_Proveedores (ya sincronizada con Exportación.csv), NO del maestro.
    Esto garantiza que proveedores nuevos (que aún no tienen productos en
    tbl_ProductoProveedor) sean incluidos en la detección de altas.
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
            df_maestro:  DataFrame del maestro ProductoProveedor (desde Access)
            df_provxart: DataFrame de ProvXArt procesado (todas las combis)
            logger:      Logger del sistema
        """
        self.df_maestro  = df_maestro
        self.df_provxart = df_provxart
        self.logger      = logger

        # Resultados de detección
        self.altas         = None
        self.cambios_nombre = None
        self.bajas         = None

        # Métricas
        self.metricas = {
            'altas_detectadas':          0,
            'cambios_nombre_detectados': 0,
            'bajas_detectadas':          0,
        }

    # ------------------------------------------------------------------ #
    # ALTAS
    # ------------------------------------------------------------------ #

    def detectar_altas(self, ids_proveedores_internacionales=None):
        """
        Detecta nuevas combinaciones producto-proveedor del EXTERIOR (ALTAS).

        Compara las combinaciones de ProvXArt contra lo que ya existe en
        tbl_ProductoProveedor. Solo considera proveedores internacionales.

        CORRECCIÓN v2.2:
            La lista de proveedores válidos debe venir de tbl_Proveedores
            (ya sincronizada con Exportación.csv), NO del maestro.
            Si se usa el maestro, un proveedor nuevo que aún no tiene
            ningún producto en tbl_ProductoProveedor nunca aparece en
            la lista y sus combinaciones no se detectan como altas.

        Args:
            ids_proveedores_internacionales:
                Iterable de códigos de proveedores del exterior.
                Obtenido desde tbl_Proveedores (ya filtrado por PA!=1 y
                EsProveedor='S').
                Si es None, se usa el maestro como fallback (comportamiento
                anterior, mantiene compatibilidad pero es menos correcto).

        Returns:
            pd.DataFrame: Combinaciones producto-proveedor que son altas.
        """
        self.logger.info("Detectando ALTAS de producto+proveedor...")

        # ── Obtener lista de proveedores internacionales válidos ──────────
        if ids_proveedores_internacionales is not None:
            # CAMINO CORRECTO: lista viene de tbl_Proveedores
            proveedores_validos = set(
                str(int(float(p))) for p in ids_proveedores_internacionales
                if pd.notna(p)
            )
            self.logger.info(
                f"  ℹ {len(proveedores_validos)} proveedores internacionales "
                f"(desde tbl_Proveedores)"
            )
        else:
            # FALLBACK: extraer del maestro (comportamiento anterior)
            # ⚠ No detecta altas de proveedores que aún no tienen productos
            campo_proveedor = CAMPOS_MAESTRO['id_proveedor']
            proveedores_validos = set(
                str(int(float(p)))
                for p in self.df_maestro[campo_proveedor].unique()
                if pd.notna(p)
            )
            self.logger.warning(
                f"  ⚠ Lista de proveedores obtenida del maestro (fallback). "
                f"Los proveedores nuevos sin productos en el maestro NO "
                f"serán detectados. Pasar ids_proveedores_internacionales "
                f"desde tbl_Proveedores para detección completa."
            )
            self.logger.info(
                f"  ℹ {len(proveedores_validos)} proveedores en maestro"
            )

        # ── Filtrar ProvXArt: solo proveedores internacionales ────────────
        # Normalizar id_proveedor en ProvXArt para comparar como string
        df_prov_filtrado = self.df_provxart.copy()
        df_prov_filtrado['id_proveedor_str'] = df_prov_filtrado['id_proveedor'].apply(
            lambda x: str(int(float(x))) if pd.notna(x) else ''
        )

        df_internacional = df_prov_filtrado[
            df_prov_filtrado['id_proveedor_str'].isin(proveedores_validos)
        ].copy()

        self.logger.info(
            f"  ℹ {len(df_internacional)} combinaciones de proveedores "
            f"internacionales en ProvXArt"
        )

        # ── Filtrar solo registros con id_ProductoProveedor válido ────────
        df_valido = df_internacional[
            df_internacional['id_ProductoProveedor'].notna()
        ].copy()

        # ── Comparar contra el maestro ────────────────────────────────────
        campo_id     = CAMPOS_MAESTRO['id']
        ids_maestro  = set(self.df_maestro[campo_id].dropna().astype(str))

        altas = df_valido[
            ~df_valido['id_ProductoProveedor'].astype(str).isin(ids_maestro)
        ].copy()

        n_total      = len(df_valido)
        n_existentes = len(df_valido) - len(altas)
        self.logger.info(
            f"  ✓ {n_total} combis en ProvXArt — "
            f"{n_existentes} ya en maestro — "
            f"{len(altas)} NUEVAS (altas)"
        )

        self.altas = altas
        self.metricas['altas_detectadas'] = len(altas)

        return altas

    # ------------------------------------------------------------------ #
    # CAMBIOS DE NOMBRE
    # ------------------------------------------------------------------ #

    def detectar_cambios_nombre(self):
        """
        Detecta cambios en las descripciones de productos.

        Compara la descripción en ProvXArt vs la descripción en el maestro
        para los registros que existen en ambos.

        Returns:
            pd.DataFrame: DataFrame con los cambios detectados
        """
        self.logger.info("Detectando CAMBIOS DE NOMBRE...")

        # Filtrar solo registros válidos de ProvXArt
        df_provxart_valido = self.df_provxart[
            self.df_provxart['id_ProductoProveedor'].notna()
        ].copy()

        # Hacer merge por id_ProductoProveedor
        campo_id          = CAMPOS_MAESTRO['id']
        campo_descripcion = CAMPOS_MAESTRO['descripcion']

        comparacion = df_provxart_valido.merge(
            self.df_maestro[[campo_id, campo_descripcion]],
            on='id_ProductoProveedor',
            how='inner',
        )

        # Detectar diferencias normalizando para comparar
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

        cambios = comparacion[comparacion['descripcion_diferente']].copy()

        self.logger.info(f"  ✓ {len(cambios)} cambios de nombre detectados")

        self.cambios_nombre = cambios
        self.metricas['cambios_nombre_detectados'] = len(cambios)

        return cambios

    # ------------------------------------------------------------------ #
    # BAJAS (no activo por defecto)
    # ------------------------------------------------------------------ #

    def detectar_bajas(self):
        """
        Detecta combinaciones que están en el maestro pero NO en ProvXArt.

        NOTA: Deshabilitado por defecto — puede tener falsos positivos.

        Returns:
            pd.DataFrame: DataFrame con las bajas detectadas
        """
        self.logger.info("Detectando BAJAS de producto+proveedor...")

        df_provxart_valido = self.df_provxart[
            self.df_provxart['id_ProductoProveedor'].notna()
        ].copy()

        campo_id = CAMPOS_MAESTRO['id']

        bajas = self.df_maestro[
            ~self.df_maestro[campo_id].isin(
                df_provxart_valido['id_ProductoProveedor']
            )
        ].copy()

        self.logger.info(f"  ✓ {len(bajas)} posibles bajas detectadas")
        self.logger.warning("  ⚠ Revisar manualmente — pueden ser falsos positivos")

        self.bajas = bajas
        self.metricas['bajas_detectadas'] = len(bajas)

        return bajas

    # ------------------------------------------------------------------ #
    # DETECTAR TODOS
    # ------------------------------------------------------------------ #

    def detectar_todos(self, ids_proveedores_internacionales=None):
        """
        Ejecuta todas las detecciones.

        Args:
            ids_proveedores_internacionales:
                Lista de códigos de proveedores del exterior.
                Si se pasa, se usa para detectar_altas() correctamente.
                Ver docstring de detectar_altas().

        Returns:
            dict: {'altas': df, 'cambios_nombre': df, 'bajas': df}
        """
        self.logger.info("=" * 80)
        self.logger.info("DETECCIÓN DE CAMBIOS ABM")
        self.logger.info("=" * 80)
        self.logger.info("")

        self.detectar_altas(ids_proveedores_internacionales)
        self.logger.info("")

        self.detectar_cambios_nombre()
        self.logger.info("")

        # Las bajas están deshabilitadas por defecto
        # self.detectar_bajas()

        return {
            'altas':         self.altas,
            'cambios_nombre': self.cambios_nombre,
            'bajas':         self.bajas,
        }

    # ------------------------------------------------------------------ #
    # GETTERS
    # ------------------------------------------------------------------ #

    def get_resultados(self):
        return {
            'altas':         self.altas,
            'cambios_nombre': self.cambios_nombre,
            'bajas':         self.bajas,
        }

    def get_metricas(self):
        return self.metricas
