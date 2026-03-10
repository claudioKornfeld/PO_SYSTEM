#!/usr/bin/env python3
"""
Módulo Conector de Base de Datos Access
Maneja toda la comunicación bidireccional con PO_Database.accdb

Tablas principales:
    - tbl_ProductoProveedor  : Maestro producto-proveedor
    - tbl_PurchaseOrders     : Cabecera de órdenes de compra
    - tbl_PO_Detalle         : Líneas de detalle de cada PO
    - tbl_Proveedores        : Datos de proveedores internacionales
    - tbl_Auditoria          : Log de todas las operaciones críticas
"""

import pandas as pd
import pyodbc
from datetime import datetime
from pathlib import Path
from utils.limpieza_datos import normalizar_texto


# ============================================================================
# CONSTANTES DEL MÓDULO
# ============================================================================

# Nombre de la BD según entorno
BD_PRODUCCION = 'PO_Database.accdb'
BD_DESARROLLO = 'PO_Database_dev.accdb'

# Nombres de tablas
TABLAS = {
    'maestro':          'tbl_ProductoProveedor',
    'purchase_orders':  'tbl_PurchaseOrders',
    'po_detalle':       'tbl_PO_Detalle',
    'proveedores':      'tbl_Proveedores',
    'auditoria':        'tbl_Auditoria',
}

# Columnas clave por tabla
COLS_MAESTRO_BD = {
    'id':                   'id_ProductoProveedor',
    'codigo':               'codigo_articulo',
    'descripcion':          'descripcion_articulo',
    'id_proveedor':         'id_proveedor',
    'precio':               'ultimo_Precio',
    'moneda':               'Moneda',
    'existencia':           'exist_Lilis',
    'nrocatalogo':          'proveedor_nrocatalogo',
    'nrostock':             'proveedor_nrostock',
    'nombre_producto':      'proveedor_nombre_producto',
}

COLS_PO = {
    'id':           'id_PO',
    'numero':       'numero_PO',
    'fecha':        'fecha_emision',
    'id_proveedor': 'id_proveedor',
    'estado':       'estado',
    'total':        'total_usd',
    'moneda':       'moneda',
    'observaciones':'observaciones',
    'usuario':      'usuario',
}

COLS_PO_DETALLE = {
    'id':                   'id_detalle',
    'id_po':                'id_PO',
    'id_prod_prov':         'id_ProductoProveedor',
    'codigo':               'codigo_articulo',
    'descripcion':          'descripcion_articulo',
    'cantidad':             'cantidad',
    'precio_unitario':      'precio_unitario',
    'moneda':               'moneda',
    'subtotal':             'subtotal',
    'nro_catalogo':         'proveedor_nrocatalogo',
}

COLS_PROVEEDORES_BD = {
    'id':           'id_proveedor',
    'nombre':       'nombre',
    'pais':         'pais',
    'email':        'email',
    'telefono':     'telefono',
    'domicilio':    'domicilio',
}

COLS_AUDITORIA = {
    'id':           'id_auditoria',
    'fecha':        'fecha_hora',
    'accion':       'accion',
    'tabla':        'tabla_afectada',
    'id_registro':  'id_registro',
    'usuario':      'usuario',
    'detalle':      'detalle',
}

# Estados válidos para una PO
ESTADOS_PO = {
    'borrador':     'BORRADOR',
    'emitida':      'EMITIDA',
    'enviada':      'ENVIADA',
    'parcial':      'RECIBIDA_PARCIAL',
    'completa':     'RECIBIDA_COMPLETA',
    'cancelada':    'CANCELADA',
}


# ============================================================================
# CLASE PRINCIPAL
# ============================================================================

class AccessConnector:
    """
    Conector bidireccional para Base de Datos Access (PO_Database.accdb)

    Uso básico:
        db = AccessConnector(rutas, logger)
        db.conectar()

        # Leer maestro
        df = db.leer_maestro()

        # Sincronizar maestro desde Excel
        db.sincronizar_maestro(df_maestro)

        # Crear una PO
        id_po = db.crear_po(id_proveedor=805, observaciones='Pedido urgente')
        db.agregar_detalle_po(id_po, items)

        db.desconectar()

    O como context manager:
        with AccessConnector(rutas, logger) as db:
            df = db.leer_maestro()
    """

    def __init__(self, rutas, logger):
        """
        Inicializa el conector

        Args:
            rutas:  Instancia de GestorRutas
            logger: Logger del sistema
        """
        self.rutas = rutas
        self.logger = logger
        self.conn = None
        self._ruta_bd = None

    # ------------------------------------------------------------------ #
    # CONEXIÓN / DESCONEXIÓN
    # ------------------------------------------------------------------ #

    def conectar(self, usar_dev=False):
        """
        Abre la conexión con la BD Access

        Args:
            usar_dev: Si True fuerza uso de la BD de desarrollo,
                      aunque el entorno sea producción.

        Returns:
            bool: True si la conexión fue exitosa

        Raises:
            FileNotFoundError: Si no se encuentra el archivo .accdb
            pyodbc.Error: Si hay error en el driver ODBC
        """
        # Determinar ruta de la BD
        # La ruta completa viene de access_db_path definida en el .ini
        if usar_dev and self.rutas.environment != 'desarrollo':
            # Forzar dev explícitamente: misma carpeta, nombre _dev
            self._ruta_bd = self.rutas.access_db_path.parent / BD_DESARROLLO
        else:
            self._ruta_bd = self.rutas.access_db_path

        nombre_bd = self._ruta_bd.name

        if not self._ruta_bd.exists():
            raise FileNotFoundError(
                f"No se encuentra la base de datos: {self._ruta_bd}\n"
                f"Verifique que el archivo exista en esa ubicación."
            )

        self.logger.info(f"Conectando a BD Access: {self._ruta_bd}...")

        try:
            conn_str = (
                r'DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};'
                f'DBQ={self._ruta_bd};'
            )
            self.conn = pyodbc.connect(conn_str)
            self.logger.info(f"  ✔ Conexión establecida: {nombre_bd}")
            return True

        except pyodbc.Error as e:
            self.logger.error(f"  ✘ Error al conectar: {e}")
            self.logger.error(
                "  ℹ Verifique que estén instalados los drivers de Access "
                "(Microsoft Access Database Engine)"
            )
            raise

    def desconectar(self):
        """Cierra la conexión con la BD"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.logger.info("  ✔ Conexión cerrada")

    def _verificar_conexion(self):
        """Verifica que haya una conexión activa"""
        if self.conn is None:
            raise ConnectionError(
                "No hay conexión activa. Llamar a conectar() primero."
            )

    # ------------------------------------------------------------------ #
    # OPERACIONES GENÉRICAS (leer / escribir / ejecutar)
    # ------------------------------------------------------------------ #

    def leer_tabla(self, nombre_tabla, where=None):
        """
        Lee una tabla completa (o filtrada) y la devuelve como DataFrame

        Args:
            nombre_tabla: Nombre de la tabla en Access
            where:        Cláusula WHERE opcional (sin la palabra WHERE)
                          Ejemplo: "estado = 'EMITIDA'"

        Returns:
            pd.DataFrame: Contenido de la tabla

        Ejemplo:
            df = db.leer_tabla('tbl_Proveedores')
            df = db.leer_tabla('tbl_PurchaseOrders', where="estado = 'EMITIDA'")
        """
        self._verificar_conexion()

        sql = f"SELECT * FROM {nombre_tabla}"
        if where:
            sql += f" WHERE {where}"

        try:
            df = pd.read_sql(sql, self.conn)
            self.logger.info(
                f"  ✔ {nombre_tabla}: {len(df)} registros leídos"
            )
            return df

        except Exception as e:
            self.logger.error(f"  ✘ Error al leer {nombre_tabla}: {e}")
            raise

    def ejecutar_query(self, sql, params=None):
        """
        Ejecuta una consulta SQL y devuelve resultados como DataFrame.
        Para INSERT/UPDATE/DELETE usa ejecutar_comando().

        Args:
            sql:    Consulta SELECT
            params: Tupla de parámetros para la consulta (opcional)

        Returns:
            pd.DataFrame: Resultados de la consulta

        Ejemplo:
            df = db.ejecutar_query(
                "SELECT * FROM tbl_PurchaseOrders WHERE id_proveedor = ?",
                params=(805,)
            )
        """
        self._verificar_conexion()

        try:
            if params:
                df = pd.read_sql(sql, self.conn, params=params)
            else:
                df = pd.read_sql(sql, self.conn)
            return df

        except Exception as e:
            self.logger.error(f"  ✘ Error en consulta: {e}")
            self.logger.error(f"  SQL: {sql}")
            raise

    def ejecutar_comando(self, sql, params=None):
        """
        Ejecuta un comando SQL que no devuelve resultados (INSERT/UPDATE/DELETE)

        Args:
            sql:    Sentencia SQL
            params: Tupla o lista de tuplas de parámetros

        Returns:
            int: Número de filas afectadas

        Ejemplo:
            db.ejecutar_comando(
                "UPDATE tbl_ProductoProveedor SET exist_Lilis = ? WHERE id_ProductoProveedor = ?",
                params=(150.0, '01001-805')
            )
        """
        self._verificar_conexion()

        cursor = self.conn.cursor()
        try:
            if params and isinstance(params[0], (list, tuple)):
                # executemany para múltiples filas
                cursor.executemany(sql, params)
            elif params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            self.conn.commit()
            filas = cursor.rowcount
            return filas

        except Exception as e:
            self.conn.rollback()
            self.logger.error(f"  ✘ Error ejecutando comando: {e}")
            self.logger.error(f"  SQL: {sql}")
            raise
        finally:
            cursor.close()

    # ------------------------------------------------------------------ #
    # MAESTRO PRODUCTO-PROVEEDOR
    # ------------------------------------------------------------------ #

    def leer_maestro(self):
        """
        Lee la tabla tbl_ProductoProveedor completa

        Returns:
            pd.DataFrame: Maestro completo desde la BD
        """
        self.logger.info("Leyendo maestro desde Access...")
        return self.leer_tabla(TABLAS['maestro'])

    def sincronizar_maestro(self, df_maestro):
        """
        Sincroniza el maestro Excel → Access.

        Estrategia UPSERT:
          - Si el id_ProductoProveedor ya existe → UPDATE de precio y existencia
          - Si no existe → INSERT del registro completo

        Args:
            df_maestro: DataFrame del maestro actualizado (desde procesador_maestro)

        Returns:
            dict: {'insertados': N, 'actualizados': N, 'errores': N}
        """
        self._verificar_conexion()

        self.logger.info("Sincronizando maestro Excel → Access...")

        # Leer IDs existentes en la BD
        df_bd = self.leer_tabla(TABLAS['maestro'])
        ids_existentes = set(df_bd[COLS_MAESTRO_BD['id']].dropna().astype(str))

        insertados = 0
        actualizados = 0
        errores = 0

        cursor = self.conn.cursor()

        try:
            for _, row in df_maestro.iterrows():
                id_val = str(row.get(COLS_MAESTRO_BD['id'], ''))

                if not id_val or id_val == 'nan':
                    errores += 1
                    continue

                try:
                    if id_val in ids_existentes:
                        # UPDATE: campos que cambian frecuentemente + campos proveedor
                        sql_update = f"""
                            UPDATE {TABLAS['maestro']}
                            SET {COLS_MAESTRO_BD['precio']}         = ?,
                                {COLS_MAESTRO_BD['existencia']}     = ?,
                                {COLS_MAESTRO_BD['nrocatalogo']}    = ?,
                                {COLS_MAESTRO_BD['nrostock']}       = ?,
                                {COLS_MAESTRO_BD['nombre_producto']}= ?
                            WHERE {COLS_MAESTRO_BD['id']} = ?
                        """
                        cursor.execute(sql_update, (
                            _safe_float(row.get(COLS_MAESTRO_BD['precio'])),
                            _safe_float(row.get(COLS_MAESTRO_BD['existencia'])),
                            str(row.get('proveedor_nrocatalogo', '') or ''),
                            str(row.get('proveedor_nrostock', '') or ''),
                            str(row.get('proveedor_nombre_producto', '') or ''),
                            id_val,
                        ))
                        actualizados += 1

                    else:
                        # INSERT completo incluyendo campos del proveedor
                        sql_insert = f"""
                            INSERT INTO {TABLAS['maestro']} (
                                {COLS_MAESTRO_BD['id']},
                                {COLS_MAESTRO_BD['codigo']},
                                {COLS_MAESTRO_BD['descripcion']},
                                {COLS_MAESTRO_BD['id_proveedor']},
                                {COLS_MAESTRO_BD['precio']},
                                {COLS_MAESTRO_BD['moneda']},
                                {COLS_MAESTRO_BD['existencia']},
                                {COLS_MAESTRO_BD['nrocatalogo']},
                                {COLS_MAESTRO_BD['nrostock']},
                                {COLS_MAESTRO_BD['nombre_producto']}
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """
                        cursor.execute(sql_insert, (
                            id_val,
                            str(row.get(COLS_MAESTRO_BD['codigo'], '')),
                            str(row.get(COLS_MAESTRO_BD['descripcion'], '')),
                            _safe_int(row.get(COLS_MAESTRO_BD['id_proveedor'])),
                            _safe_float(row.get(COLS_MAESTRO_BD['precio'])),
                            str(row.get(COLS_MAESTRO_BD['moneda'], 'USD')),
                            _safe_float(row.get(COLS_MAESTRO_BD['existencia'])),
                            str(row.get('proveedor_nrocatalogo', '') or ''),
                            str(row.get('proveedor_nrostock', '') or ''),
                            str(row.get('proveedor_nombre_producto', '') or ''),
                        ))
                        insertados += 1

                except Exception as e:
                    self.logger.warning(f"  ⚠ Error en registro {id_val}: {e}")
                    errores += 1
                    continue

            self.conn.commit()

        except Exception as e:
            self.conn.rollback()
            self.logger.error(f"  ✘ Error en sincronización: {e}")
            raise
        finally:
            cursor.close()

        self.logger.info(
            f"  ✔ Sincronización completa: "
            f"{insertados} insertados, {actualizados} actualizados, {errores} errores"
        )

        self._registrar_auditoria(
            accion='SINCRONIZAR_MAESTRO',
            tabla=TABLAS['maestro'],
            detalle=f"Insertados={insertados}, Actualizados={actualizados}, Errores={errores}"
        )

        return {'insertados': insertados, 'actualizados': actualizados, 'errores': errores}

    # ------------------------------------------------------------------ #
    # PROVEEDORES
    # ------------------------------------------------------------------ #

    def leer_proveedores(self):
        """
        Lee la tabla tbl_Proveedores completa

        Returns:
            pd.DataFrame: Proveedores desde la BD
        """
        self.logger.info("Leyendo proveedores desde Access...")
        return self.leer_tabla(TABLAS['proveedores'])

    def sincronizar_proveedores(self, df_proveedores):
        """
        Sincroniza proveedores desde ExportaciOn.csv → Access.

        Solo inserta/actualiza proveedores que no existen aún.

        Args:
            df_proveedores: DataFrame de proveedores internacionales
                            (ya filtrado por CargadorDatos)

        Returns:
            dict: {'insertados': N, 'actualizados': N}
        """
        self._verificar_conexion()

        self.logger.info("Sincronizando proveedores → Access...")

        df_bd = self.leer_tabla(TABLAS['proveedores'])
        ids_existentes = set(df_bd[COLS_PROVEEDORES_BD['id']].dropna().astype(str))

        insertados = 0
        actualizados = 0

        cursor = self.conn.cursor()

        try:
            for _, row in df_proveedores.iterrows():
                id_prov = str(_safe_int(row.get('Código', row.get('codigo', ''))))

                if not id_prov or id_prov == 'None':
                    continue

                if id_prov in ids_existentes:
                    # UPDATE nombre y email (puede cambiar)
                    sql = f"""
                        UPDATE {TABLAS['proveedores']}
                        SET {COLS_PROVEEDORES_BD['nombre']} = ?,
                            {COLS_PROVEEDORES_BD['email']}  = ?
                        WHERE {COLS_PROVEEDORES_BD['id']} = ?
                    """
                    cursor.execute(sql, (
                        str(row.get('Nombre', '')),
                        str(row.get('email Empresa', '')),
                        id_prov,
                    ))
                    actualizados += 1

                else:
                    sql = f"""
                        INSERT INTO {TABLAS['proveedores']} (
                            {COLS_PROVEEDORES_BD['id']},
                            {COLS_PROVEEDORES_BD['nombre']},
                            {COLS_PROVEEDORES_BD['pais']},
                            {COLS_PROVEEDORES_BD['email']},
                            {COLS_PROVEEDORES_BD['telefono']},
                            {COLS_PROVEEDORES_BD['domicilio']}
                        ) VALUES (?, ?, ?, ?, ?, ?)
                    """
                    cursor.execute(sql, (
                        id_prov,
                        str(row.get('Nombre', '')),
                        str(row.get('PA', '')),
                        str(row.get('email Empresa', '')),
                        str(row.get('Teléfonos', '')),
                        str(row.get('Domicilio', '')),
                    ))
                    insertados += 1

            self.conn.commit()

        except Exception as e:
            self.conn.rollback()
            self.logger.error(f"  ✘ Error sincronizando proveedores: {e}")
            raise
        finally:
            cursor.close()

        self.logger.info(
            f"  ✔ Proveedores: {insertados} insertados, {actualizados} actualizados"
        )

        return {'insertados': insertados, 'actualizados': actualizados}

    # ------------------------------------------------------------------ #
    # PURCHASE ORDERS
    # ------------------------------------------------------------------ #

    def get_proximo_numero_po(self):
        """
        Obtiene el próximo número de PO para el año actual.

        Formato: PO-YYYY-NNNNN (ej: PO-2026-00001)

        Returns:
            str: Próximo número de PO
        """
        self._verificar_conexion()

        año_actual = datetime.now().year
        prefijo = f"PO-{año_actual}-"

        sql = f"""
            SELECT {COLS_PO['numero']}
            FROM {TABLAS['purchase_orders']}
            WHERE {COLS_PO['numero']} LIKE '{prefijo}%'
            ORDER BY {COLS_PO['numero']} DESC
        """

        try:
            df = pd.read_sql(sql, self.conn)

            if df.empty:
                siguiente = 1
            else:
                ultimo = df.iloc[0][COLS_PO['numero']]
                # Extraer número secuencial del último: "PO-2026-00042" → 42
                siguiente = int(ultimo.split('-')[-1]) + 1

            return f"{prefijo}{siguiente:05d}"

        except Exception as e:
            self.logger.error(f"  ✘ Error obteniendo número de PO: {e}")
            raise

    def crear_po(self, id_proveedor, moneda='USD', observaciones='', usuario='sistema', fecha=None):
        """
        Crea una nueva Purchase Order en estado BORRADOR

        Args:
            id_proveedor:   Código del proveedor internacional
            moneda:         Moneda de la PO ('USD', 'EUR', etc.)
            observaciones:  Texto libre
            usuario:        Usuario que crea la PO

        Returns:
            str: id_PO del registro creado (número de PO)

        Ejemplo:
            id_po = db.crear_po(id_proveedor=805, observaciones='Pedido urgente')
        """
        self._verificar_conexion()

        numero_po = self.get_proximo_numero_po()
        fecha_now = fecha if fecha else datetime.now()

        sql = f"""
            INSERT INTO {TABLAS['purchase_orders']} (
                {COLS_PO['numero']},
                {COLS_PO['fecha']},
                {COLS_PO['id_proveedor']},
                {COLS_PO['estado']},
                {COLS_PO['total']},
                {COLS_PO['moneda']},
                {COLS_PO['observaciones']},
                {COLS_PO['usuario']}
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """

        self.ejecutar_comando(sql, params=(
            numero_po,
            fecha_now,
            int(id_proveedor),
            ESTADOS_PO['borrador'],
            0.0,           # total se calcula al agregar detalle
            moneda,
            observaciones,
            usuario,
        ))

        self.logger.info(f"  ✔ PO creada: {numero_po} (proveedor {id_proveedor})")

        self._registrar_auditoria(
            accion='CREAR_PO',
            tabla=TABLAS['purchase_orders'],
            id_registro=numero_po,
            detalle=f"Proveedor={id_proveedor}, Moneda={moneda}",
            usuario=usuario,
        )

        return numero_po

    def agregar_detalle_po(self, numero_po, items):
        """
        Agrega líneas de detalle a una PO existente y recalcula el total.

        Args:
            numero_po: Número de PO (ej: 'PO-2026-00001')
            items:     Lista de dicts con las claves:
                         - id_ProductoProveedor
                         - codigo_articulo
                         - descripcion_articulo
                         - cantidad
                         - precio_unitario
                         - moneda             (opcional, default 'USD')
                         - proveedor_nrocatalogo (opcional)

        Returns:
            float: Total recalculado de la PO

        Ejemplo:
            items = [
                {
                    'id_ProductoProveedor': '01001-805',
                    'codigo_articulo': '01001',
                    'descripcion_articulo': 'CATETER 18G',
                    'cantidad': 100,
                    'precio_unitario': 2.50,
                },
            ]
            total = db.agregar_detalle_po('PO-2026-00001', items)
        """
        self._verificar_conexion()

        if not items:
            self.logger.warning("  ⚠ Lista de items vacía, nada que agregar")
            return 0.0

        sql_insert = f"""
            INSERT INTO {TABLAS['po_detalle']} (
                {COLS_PO_DETALLE['id_po']},
                {COLS_PO_DETALLE['id_prod_prov']},
                {COLS_PO_DETALLE['codigo']},
                {COLS_PO_DETALLE['descripcion']},
                {COLS_PO_DETALLE['cantidad']},
                {COLS_PO_DETALLE['precio_unitario']},
                {COLS_PO_DETALLE['moneda']},
                {COLS_PO_DETALLE['subtotal']},
                {COLS_PO_DETALLE['nro_catalogo']}
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        cursor = self.conn.cursor()
        total_po = 0.0

        try:
            for item in items:
                cantidad   = float(item.get('cantidad', 0))
                precio_u   = float(item.get('precio_unitario', 0))
                subtotal   = round(cantidad * precio_u, 4)
                total_po  += subtotal

                cursor.execute(sql_insert, (
                    numero_po,
                    str(item.get('id_ProductoProveedor', '')),
                    str(item.get('codigo_articulo', '')),
                    str(item.get('descripcion_articulo', '')),
                    cantidad,
                    precio_u,
                    str(item.get('moneda', 'USD')),
                    subtotal,
                    str(item.get('proveedor_nrocatalogo', '')),
                ))

            # Actualizar total en cabecera
            sql_total = f"""
                UPDATE {TABLAS['purchase_orders']}
                SET {COLS_PO['total']} = ?
                WHERE {COLS_PO['numero']} = ?
            """
            cursor.execute(sql_total, (round(total_po, 2), numero_po))

            self.conn.commit()
            self.logger.info(
                f"  ✔ {len(items)} ítems agregados a {numero_po} "
                f"(Total: {total_po:.2f})"
            )
            return round(total_po, 2)

        except Exception as e:
            self.conn.rollback()
            self.logger.error(f"  ✘ Error agregando detalle a {numero_po}: {e}")
            raise
        finally:
            cursor.close()

    def cambiar_estado_po(self, numero_po, nuevo_estado, usuario='sistema'):
        """
        Cambia el estado de una PO

        Args:
            numero_po:     Número de PO
            nuevo_estado:  Clave de ESTADOS_PO (ej: 'emitida', 'cancelada')
            usuario:       Usuario que realiza el cambio

        Returns:
            bool: True si se actualizó correctamente

        Ejemplo:
            db.cambiar_estado_po('PO-2026-00001', 'emitida')
        """
        self._verificar_conexion()

        if nuevo_estado not in ESTADOS_PO:
            raise ValueError(
                f"Estado '{nuevo_estado}' no válido. "
                f"Opciones: {list(ESTADOS_PO.keys())}"
            )

        estado_bd = ESTADOS_PO[nuevo_estado]

        sql = f"""
            UPDATE {TABLAS['purchase_orders']}
            SET {COLS_PO['estado']} = ?
            WHERE {COLS_PO['numero']} = ?
        """
        filas = self.ejecutar_comando(sql, params=(estado_bd, numero_po))

        if filas == 0:
            raise ValueError(f"PO '{numero_po}' no encontrada")

        self.logger.info(f"  ✔ {numero_po}: estado → {estado_bd}")

        self._registrar_auditoria(
            accion=f'CAMBIO_ESTADO_PO',
            tabla=TABLAS['purchase_orders'],
            id_registro=numero_po,
            detalle=f"Nuevo estado={estado_bd}",
            usuario=usuario,
        )
        return True

    def leer_pos_por_proveedor(self, id_proveedor, solo_activas=True):
        """
        Lee todas las PO de un proveedor

        Args:
            id_proveedor:  Código del proveedor
            solo_activas:  Si True excluye CANCELADAS

        Returns:
            pd.DataFrame: POs del proveedor
        """
        where = f"{COLS_PO['id_proveedor']} = {int(id_proveedor)}"
        if solo_activas:
            where += f" AND {COLS_PO['estado']} <> '{ESTADOS_PO['cancelada']}'"

        return self.leer_tabla(TABLAS['purchase_orders'], where=where)

    def leer_detalle_po(self, numero_po):
        """
        Lee el detalle completo de una PO

        Args:
            numero_po: Número de PO

        Returns:
            pd.DataFrame: Líneas de detalle
        """
        where = f"{COLS_PO_DETALLE['id_po']} = '{numero_po}'"
        return self.leer_tabla(TABLAS['po_detalle'], where=where)


    # ------------------------------------------------------------------ #
    # ABM — APLICAR CAMBIOS Y ALTAS A tbl_ProductoProveedor
    # ------------------------------------------------------------------ #

    def aplicar_cambios_nombre(self, df_cambios):
        """
        Aplica los cambios de descripción detectados a tbl_ProductoProveedor.

        Para cada fila del reporte de cambios, actualiza descripcion_articulo
        con la descripción de Gecom (columna 'Descripción en Gecom').

        Args:
            df_cambios: DataFrame del reporte de cambios con columnas:
                        'ID Producto-Proveedor', 'Descripción en Gecom'
                        (nombres ya renombrados por GeneradorReportes)

        Returns:
            dict: {'actualizados': N, 'errores': N}
        """
        self._verificar_conexion()

        if df_cambios is None or len(df_cambios) == 0:
            self.logger.info("  ℹ No hay cambios de nombre para aplicar en Access")
            return {'actualizados': 0, 'errores': 0}

        self.logger.info(f"Aplicando {len(df_cambios)} cambios de descripción → Access...")

        actualizados = 0
        errores      = 0
        cursor       = self.conn.cursor()

        try:
            for _, row in df_cambios.iterrows():
                id_pp     = str(row.get('ID Producto-Proveedor', '')).strip()
                # Normalizar descripción antes de grabar: strip + upper + colapsar espacios
                # Así la próxima ejecución no vuelve a detectar diferencias residuales
                desc_gecom = normalizar_texto(str(row.get('Descripción en Gecom', '') or '')) or ''

                if not id_pp or id_pp == 'nan':
                    errores += 1
                    continue

                try:
                    sql = f"""
                        UPDATE {TABLAS['maestro']}
                        SET {COLS_MAESTRO_BD['descripcion']} = ?
                        WHERE {COLS_MAESTRO_BD['id']} = ?
                    """
                    cursor.execute(sql, (desc_gecom, id_pp))
                    actualizados += 1

                except Exception as e:
                    self.logger.warning(f"  ⚠ Error actualizando {id_pp}: {e}")
                    errores += 1

            self.conn.commit()

        except Exception as e:
            self.conn.rollback()
            self.logger.error(f"  ✘ Error aplicando cambios de nombre: {e}")
            raise
        finally:
            cursor.close()

        self.logger.info(
            f"  ✔ Cambios de descripción: {actualizados} actualizados, {errores} errores"
        )

        self._registrar_auditoria(
            accion='APLICAR_CAMBIOS_NOMBRE',
            tabla=TABLAS['maestro'],
            detalle=f"Actualizados={actualizados}, Errores={errores}",
        )

        return {'actualizados': actualizados, 'errores': errores}

    def insertar_altas(self, df_altas):
        """
        Inserta las altas detectadas en tbl_ProductoProveedor.

        Solo inserta registros que NO existan aún (por id_ProductoProveedor).
        Los campos ANMAT y otros datos faltantes quedan en NULL para
        completar manualmente desde el reporte de altas.

        Args:
            df_altas: DataFrame con las altas detectadas por DetectorCambios.
                      Columnas esperadas (las del DataFrame original, antes
                      de renombrar para el Excel):
                        'id_ProductoProveedor', 'Código_limpio',
                        'Descripción', 'id_proveedor'

        Returns:
            dict: {'insertados': N, 'ya_existian': N, 'errores': N}
        """
        self._verificar_conexion()

        if df_altas is None or len(df_altas) == 0:
            self.logger.info("  ℹ No hay altas para insertar en Access")
            return {'insertados': 0, 'ya_existian': 0, 'errores': 0}

        self.logger.info(f"Insertando {len(df_altas)} altas → tbl_ProductoProveedor...")

        # Leer IDs existentes para no duplicar
        df_bd        = self.leer_tabla(TABLAS['maestro'])
        ids_existentes = set(df_bd[COLS_MAESTRO_BD['id']].dropna().astype(str))

        insertados  = 0
        ya_existian = 0
        errores     = 0
        cursor      = self.conn.cursor()

        sql_insert = f"""
            INSERT INTO {TABLAS['maestro']} (
                {COLS_MAESTRO_BD['id']},
                {COLS_MAESTRO_BD['codigo']},
                {COLS_MAESTRO_BD['descripcion']},
                {COLS_MAESTRO_BD['id_proveedor']},
                {COLS_MAESTRO_BD['precio']},
                {COLS_MAESTRO_BD['moneda']},
                {COLS_MAESTRO_BD['existencia']}
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        try:
            for _, row in df_altas.iterrows():
                id_pp = str(row.get('id_ProductoProveedor', '')).strip()

                if not id_pp or id_pp == 'nan':
                    errores += 1
                    continue

                if id_pp in ids_existentes:
                    ya_existian += 1
                    continue

                try:
                    cursor.execute(sql_insert, (
                        id_pp,
                        str(row.get('Código_limpio', '') or ''),
                        # Normalizar descripción al insertar para que la próxima
                        # ejecución no detecte diferencias residuales de espacios/mayúsculas
                        normalizar_texto(str(row.get('Descripción', '') or '')) or '',
                        _safe_int(row.get('id_proveedor')),
                        None,    # ultimo_Precio: sin dato inicial
                        'USD',   # Moneda por defecto
                        None,    # exist_Lilis: sin dato inicial
                    ))
                    ids_existentes.add(id_pp)   # evitar duplicados dentro del mismo lote
                    insertados += 1

                except Exception as e:
                    self.logger.warning(f"  ⚠ Error insertando alta {id_pp}: {e}")
                    errores += 1

            self.conn.commit()

        except Exception as e:
            self.conn.rollback()
            self.logger.error(f"  ✘ Error insertando altas: {e}")
            raise
        finally:
            cursor.close()

        self.logger.info(
            f"  ✔ Altas: {insertados} insertadas, "
            f"{ya_existian} ya existían, {errores} errores"
        )

        self._registrar_auditoria(
            accion='INSERTAR_ALTAS',
            tabla=TABLAS['maestro'],
            detalle=f"Insertados={insertados}, YaExistian={ya_existian}, Errores={errores}",
        )

        return {'insertados': insertados, 'ya_existian': ya_existian, 'errores': errores}

    # ------------------------------------------------------------------ #
    # AUDITORÍA
    # ------------------------------------------------------------------ #

    def _registrar_auditoria(self, accion, tabla, id_registro='', detalle='', usuario='sistema'):
        """
        Inserta un registro en tbl_Auditoria (uso interno)

        Args:
            accion:      Nombre de la operación
            tabla:       Tabla afectada
            id_registro: ID del registro involucrado
            detalle:     Texto descriptivo libre
            usuario:     Usuario que realizó la acción
        """
        try:
            sql = f"""
                INSERT INTO {TABLAS['auditoria']} (
                    {COLS_AUDITORIA['fecha']},
                    {COLS_AUDITORIA['accion']},
                    {COLS_AUDITORIA['tabla']},
                    {COLS_AUDITORIA['id_registro']},
                    {COLS_AUDITORIA['usuario']},
                    {COLS_AUDITORIA['detalle']}
                ) VALUES (?, ?, ?, ?, ?, ?)
            """
            cursor = self.conn.cursor()
            cursor.execute(sql, (
                datetime.now(),
                accion,
                tabla,
                str(id_registro),
                usuario,
                detalle,
            ))
            self.conn.commit()
            cursor.close()

        except Exception as e:
            # La auditoría nunca debe interrumpir el flujo principal
            self.logger.warning(f"  ⚠ No se pudo registrar auditoría: {e}")

    def leer_auditoria(self, dias=30):
        """
        Lee los últimos N días de auditoría

        Args:
            dias: Número de días hacia atrás a consultar

        Returns:
            pd.DataFrame: Registros de auditoría
        """
        from datetime import timedelta
        desde = (datetime.now() - timedelta(days=dias)).strftime('%Y-%m-%d')
        where = f"{COLS_AUDITORIA['fecha']} >= #{desde}#"
        return self.leer_tabla(TABLAS['auditoria'], where=where)

    # ------------------------------------------------------------------ #
    # TÉRMINOS DE PAGO Y VENTA
    # ------------------------------------------------------------------ #

    # ------------------------------------------------------------------ #
    # PAÍSES
    # ------------------------------------------------------------------ #

    def leer_nombre_pais(self, codigo):
        """
        Retorna el nombre del país dado su código Gecom.

        Args:
            codigo: Código numérico del país (ej: 6)

        Returns:
            str: Nombre del país, o el código como string si no se encuentra
        """
        try:
            df = self.ejecutar_query(
                "SELECT nombre FROM tbl_Paises WHERE codigo = ?",
                params=(int(codigo),)
            )
            if not df.empty:
                return str(df.iloc[0]['nombre'])
        except Exception:
            pass
        return str(codigo)

    def poblar_paises(self, ruta_csv):
        """
        Carga la tabla tbl_Paises desde el CSV de Gecom.
        Solo inserta si la tabla está vacía (idempotente).

        Args:
            ruta_csv: Path al archivo paises.csv
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM tbl_Paises")
        if cursor.fetchone()[0] > 0:
            cursor.close()
            return  # Ya tiene datos, no tocar

        import csv
        with open(ruta_csv, encoding='latin-1') as f:
            reader = csv.DictReader(f, delimiter=';')
            for row in reader:
                try:
                    codigo = int(row.get('Código') or row.get('Codigo', 0))
                    nombre = str(row.get('Nombre', '')).strip()
                    if codigo and nombre:
                        cursor.execute(
                            "INSERT INTO tbl_Paises (codigo, nombre) VALUES (?, ?)",
                            (codigo, nombre)
                        )
                except (ValueError, TypeError):
                    continue

        self.conn.commit()
        cursor.execute("SELECT COUNT(*) FROM tbl_Paises")
        n = cursor.fetchone()[0]
        cursor.close()
        self.logger.info(f"  ✔ tbl_Paises: {n} países cargados")

    def leer_terminos_pago(self):
        """Retorna lista de términos de pago disponibles"""
        df = self.leer_tabla('tbl_TerminosPago')
        return df['descripcion'].tolist() if not df.empty else []

    def leer_terminos_venta(self):
        """Retorna lista de términos de venta disponibles"""
        df = self.leer_tabla('tbl_TerminosVenta')
        return df['descripcion'].tolist() if not df.empty else []

    def poblar_terminos_iniciales(self):
        """
        Inserta los valores iniciales en tbl_TerminosPago y tbl_TerminosVenta
        si todavía están vacías. Idempotente: se puede llamar múltiples veces.
        """
        terminos_pago = [
            'Anticipado',
            'A la recepción',
            '30 días',
            '60 días',
        ]
        terminos_venta = [
            'FOB',
            'FOB MIAMI',
            'DAT BUENOS AIRES',
            'CIF',
            'CTP MIAMI',
            'EXW',
        ]

        cursor = self.conn.cursor()

        # Poblar términos de pago solo si la tabla está vacía
        cursor.execute("SELECT COUNT(*) FROM tbl_TerminosPago")
        if cursor.fetchone()[0] == 0:
            for t in terminos_pago:
                cursor.execute(
                    "INSERT INTO tbl_TerminosPago (descripcion) VALUES (?)", (t,)
                )
            self.conn.commit()
            self.logger.info(f"  ✔ tbl_TerminosPago: {len(terminos_pago)} valores iniciales cargados")

        # Poblar términos de venta solo si la tabla está vacía
        cursor.execute("SELECT COUNT(*) FROM tbl_TerminosVenta")
        if cursor.fetchone()[0] == 0:
            for t in terminos_venta:
                cursor.execute(
                    "INSERT INTO tbl_TerminosVenta (descripcion) VALUES (?)", (t,)
                )
            self.conn.commit()
            self.logger.info(f"  ✔ tbl_TerminosVenta: {len(terminos_venta)} valores iniciales cargados")

        cursor.close()

    # ------------------------------------------------------------------ #
    # CONTEXT MANAGER
    # ------------------------------------------------------------------ #

    def __enter__(self):
        self.conectar()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.desconectar()
        # No suprimir excepciones
        return False

    def __str__(self):
        estado = "conectado" if self.conn else "desconectado"
        bd = self._ruta_bd.name if self._ruta_bd else "—"
        return f"AccessConnector(bd={bd}, estado={estado})"


# ============================================================================
# HELPERS PRIVADOS
# ============================================================================

def _safe_float(valor):
    """Convierte a float de forma segura; retorna None si no es posible"""
    if valor is None:
        return None
    try:
        import math
        f = float(valor)
        return None if math.isnan(f) else f
    except (ValueError, TypeError):
        return None


def _safe_int(valor):
    """Convierte a int de forma segura; retorna None si no es posible"""
    if valor is None:
        return None
    try:
        return int(float(valor))
    except (ValueError, TypeError):
        return None


# ============================================================================
# SCRIPT DE CREACIÓN DE TABLAS (helper para primera vez)
# ============================================================================

def inicializar_base_datos(rutas, logger):
    """
    Crea las tablas necesarias en la BD Access si todavía no existen.

    REGLA FUNDAMENTAL:
        tbl_ProductoProveedor NUNCA se crea desde cero si ya existe.
        Es la tabla maestra del negocio y solo se actualiza mediante
        sincronizar_maestro(). Este función se niega a tocarla si
        ya tiene datos.

    Tablas que crea (solo si no existen):
        - tbl_Proveedores
        - tbl_ProductoProveedor   ← solo si la tabla NO existe aún
        - tbl_PurchaseOrders
        - tbl_PO_Detalle
        - tbl_Auditoria

    Args:
        rutas:  Instancia de GestorRutas
        logger: Logger del sistema

    Returns:
        dict: {'creadas': [lista], 'existentes': [lista], 'protegidas': [lista]}
    """
    creadas    = []
    existentes = []
    protegidas = []   # tablas que ya tienen datos y no se tocaron

    # Definición de cada tabla en orden de creación
    # (las dependientes van después de las que referencian)
    definiciones = [
        (
            'tbl_Proveedores',
            """
            CREATE TABLE tbl_Proveedores (
                id_proveedor  INTEGER   NOT NULL PRIMARY KEY,
                nombre        TEXT(200) NOT NULL,
                pais          TEXT(10),
                email         TEXT(150),
                telefono      TEXT(50),
                domicilio     TEXT(250)
            )
            """
        ),
        (
            # ⚠ TABLA MAESTRA: nunca se recrea si ya tiene datos
            'tbl_ProductoProveedor',
            """
            CREATE TABLE tbl_ProductoProveedor (
                id_ProductoProveedor  TEXT(20)  NOT NULL PRIMARY KEY,
                codigo_articulo       TEXT(10),
                descripcion_articulo  TEXT(255),
                id_proveedor          INTEGER,
                ultimo_Precio         DOUBLE,
                Moneda                TEXT(5),
                exist_Lilis           DOUBLE
            )
            """
        ),
        (
            'tbl_PurchaseOrders',
            """
            CREATE TABLE tbl_PurchaseOrders (
                numero_PO      TEXT(20)  NOT NULL PRIMARY KEY,
                fecha_emision  DATETIME  NOT NULL,
                id_proveedor   INTEGER   NOT NULL,
                estado         TEXT(30)  NOT NULL,
                total_usd      DOUBLE,
                moneda         TEXT(5),
                observaciones  MEMO,
                usuario        TEXT(50)
            )
            """
        ),
        (
            'tbl_PO_Detalle',
            """
            CREATE TABLE tbl_PO_Detalle (
                id_detalle            COUNTER   PRIMARY KEY,
                id_PO                 TEXT(20)  NOT NULL,
                id_ProductoProveedor  TEXT(20),
                codigo_articulo       TEXT(10),
                descripcion_articulo  TEXT(255),
                cantidad              DOUBLE    NOT NULL,
                precio_unitario       DOUBLE    NOT NULL,
                moneda                TEXT(5),
                subtotal              DOUBLE,
                proveedor_nrocatalogo TEXT(100)
            )
            """
        ),
        (
            'tbl_Auditoria',
            """
            CREATE TABLE tbl_Auditoria (
                id_auditoria   COUNTER   PRIMARY KEY,
                fecha_hora     DATETIME  NOT NULL,
                accion         TEXT(100) NOT NULL,
                tabla_afectada TEXT(100),
                id_registro    TEXT(100),
                usuario        TEXT(50),
                detalle        MEMO
            )
            """
        ),
        (
            'tbl_Paises',
            """
            CREATE TABLE tbl_Paises (
                codigo      INTEGER   NOT NULL PRIMARY KEY,
                nombre      TEXT(100) NOT NULL
            )
            """
        ),
        (
            'tbl_TerminosPago',
            """
            CREATE TABLE tbl_TerminosPago (
                id           COUNTER  PRIMARY KEY,
                descripcion  TEXT(100) NOT NULL
            )
            """
        ),
        (
            'tbl_TerminosVenta',
            """
            CREATE TABLE tbl_TerminosVenta (
                id           COUNTER  PRIMARY KEY,
                descripcion  TEXT(100) NOT NULL
            )
            """
        ),
    ]

    TABLA_MAESTRA = 'tbl_ProductoProveedor'

    with AccessConnector(rutas, logger) as db:
        cursor = db.conn.cursor()

        # Obtener lista de tablas existentes en la BD
        tablas_existentes = {
            row.table_name
            for row in cursor.tables(tableType='TABLE')
        }

        for nombre_tabla, sql_create in definiciones:

            if nombre_tabla in tablas_existentes:
                # La tabla ya existe → verificar si tiene datos
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {nombre_tabla}")
                    n_registros = cursor.fetchone()[0]
                except Exception:
                    n_registros = 0

                if nombre_tabla == TABLA_MAESTRA and n_registros > 0:
                    # PROTECCIÓN: tabla maestra con datos → nunca tocar
                    logger.info(
                        f"  🔒 {nombre_tabla}: PROTEGIDA "
                        f"({n_registros} registros, no se modifica)"
                    )
                    protegidas.append(nombre_tabla)
                else:
                    logger.info(f"  ℹ  {nombre_tabla}: ya existe ({n_registros} registros)")
                    existentes.append(nombre_tabla)

            else:
                # La tabla no existe → crearla
                try:
                    cursor.execute(sql_create)
                    db.conn.commit()
                    logger.info(f"  ✔ {nombre_tabla}: creada")
                    creadas.append(nombre_tabla)

                    # Registrar en auditoría (si tbl_Auditoria ya fue creada)
                    if 'tbl_Auditoria' in tablas_existentes or nombre_tabla == 'tbl_Auditoria':
                        db._registrar_auditoria(
                            accion='CREAR_TABLA',
                            tabla=nombre_tabla,
                            detalle='Tabla creada por inicializar_base_datos()',
                        )

                except Exception as e:
                    logger.error(f"  ✘ Error al crear {nombre_tabla}: {e}")
                    raise

        cursor.close()

        # Poblar términos iniciales si las tablas fueron recién creadas
        db.poblar_terminos_iniciales()

        # Poblar países desde CSV si existe
        ruta_csv_paises = rutas.get_archivo_entrada('paises.csv')  # case-insensitive, Z:\Gc9\
        if ruta_csv_paises.exists():
            db.poblar_paises(ruta_csv_paises)
        else:
            logger.warning(f"  ⚠ No se encontró paises.csv en {rutas.gecom_exports}")

    logger.info("")
    logger.info(f"  Tablas creadas:    {creadas or '—'}")
    logger.info(f"  Tablas existentes: {existentes or '—'}")
    logger.info(f"  Tablas protegidas: {protegidas or '—'}")

    return {'creadas': creadas, 'existentes': existentes, 'protegidas': protegidas}


# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    from config.rutas import get_rutas
    from utils.logger import get_logger

    rutas  = get_rutas()
    logger = get_logger('TestAccess')

    print("=" * 60)
    print("TEST AccessConnector")
    print("=" * 60)
    print()

    # PASO 1: Inicializar BD (crea tablas que falten, protege el maestro)
    print("--- Inicializando base de datos ---")
    try:
        resultado = inicializar_base_datos(rutas, logger)
        print(f"  Creadas:    {resultado['creadas']}")
        print(f"  Existentes: {resultado['existentes']}")
        print(f"  Protegidas: {resultado['protegidas']}")
    except FileNotFoundError as e:
        print(f"\n⚠  Archivo .accdb no encontrado: {e}")
        print("   Cree primero el archivo vacío en 08_BASE_DATOS/access_db/")
        raise SystemExit(1)

    print()

    # PASO 2: Operaciones de lectura
    print("--- Leyendo datos ---")
    try:
        with AccessConnector(rutas, logger) as db:

            df_maestro = db.leer_maestro()
            print(f"  Maestro:     {len(df_maestro)} registros")

            df_prov = db.leer_proveedores()
            print(f"  Proveedores: {len(df_prov)} registros")

            siguiente_po = db.get_proximo_numero_po()
            print(f"  Próxima PO:  {siguiente_po}")

            df_audit = db.leer_auditoria(dias=7)
            print(f"  Auditoría (7 días): {len(df_audit)} registros")

        print()
        print("✔ AccessConnector funcionando correctamente")

    except Exception as e:
        print(f"\n✘ Error: {e}")
        import traceback
        traceback.print_exc()
