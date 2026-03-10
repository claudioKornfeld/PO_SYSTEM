#!/usr/bin/env python3
"""
Script Principal del Sistema de Purchase Orders (PO)
Orquesta el flujo completo de procesamiento.

FLUJO CORREGIDO v2.2 (Access-céntrico):
    1.  Inicializar / verificar estructura de la BD Access
    2.  Abrir conexión Access
    3.  Cargar archivos CSV desde Gecom
    4.  Sincronizar proveedores → tbl_Proveedores  ← PRIMERO (antes de detectar altas)
    5.  Cargar maestro desde tbl_ProductoProveedor ← FUENTE DE VERDAD
    6.  Actualizar existencias en memoria
    7.  Actualizar precios en memoria
    8.  Detectar cambios ABM usando lista de proveedores de tbl_Proveedores
        (garantiza que proveedores nuevos sean incluidos en altas)
    9.  Aplicar cambios ABM → Access + memoria
   10.  Generar reportes Excel de control ← solo auditoría
   11.  Volcar maestro actualizado → Access
   12.  Resumen y log de auditoría

CAMBIOS v2.2:
    - Paso 4 (sincronizar proveedores) se ejecuta ANTES del paso 8 (detectar altas).
      Esto garantiza que los proveedores nuevos ya estén en tbl_Proveedores
      cuando se buscan las altas en ProvXArt.
    - DetectorCambios.detectar_todos() recibe la lista de IDs de proveedores
      internacionales desde tbl_Proveedores (no desde el maestro).
    - Logger configurado para mostrar solo errores y mensaje final en consola.
      Los detalles van al archivo de log.
"""

import sys
from datetime import datetime
from pathlib import Path

script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

from config import get_rutas, MENSAJES, SISTEMA, VERSION
from utils import get_logger, log_auditoria
from utils.access_connector import AccessConnector, inicializar_base_datos
from core import (
    CargadorDatos,
    ProcesadorMaestro,
    DetectorCambios,
    GeneradorReportes,
)


def main():
    """Función principal del sistema"""

    # ==================== INICIALIZACIÓN ====================

    try:
        rutas  = get_rutas()
        logger = get_logger('Main')
    except Exception as e:
        print(f"❌ Error al inicializar sistema: {e}")
        print("Verifique que los archivos de configuración existan en 10_CONFIG/")
        return 1

    logger.info("=" * 80)
    logger.info(f"{SISTEMA} v{VERSION}")
    logger.info("=" * 80)
    logger.info(f"Fecha de proceso: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Entorno: {rutas.environment}")
    logger.info("")

    try:
        rutas.crear_directorios()
    except Exception as e:
        logger.error(f"Error al crear directorios: {e}")
        return 1

    archivos_faltantes = rutas.verificar_archivos_entrada()
    if archivos_faltantes:
        logger.error("❌ Archivos de entrada faltantes:")
        for archivo in archivos_faltantes:
            logger.error(f"  - {archivo}")
        logger.error("\nColoque los archivos necesarios en la carpeta de entrada.")
        return 1

    # ==================== VERIFICAR / INICIALIZAR BD ACCESS ====================

    logger.info("=" * 80)
    logger.info("VERIFICANDO BASE DE DATOS ACCESS")
    logger.info("=" * 80)
    logger.info("")

    try:
        inicializar_base_datos(rutas, logger)
        logger.info("")
    except FileNotFoundError as e:
        msg = f"BD Access no encontrada: {e}"
        logger.error(f"❌ {msg}")
        print(f"\n❌ ERROR: {msg}")
        return 1
    except Exception as e:
        msg = f"Error al inicializar BD Access: {e}"
        logger.error(f"❌ {msg}")
        print(f"\n❌ ERROR: {msg}")
        return 1

    # ==================== CARGA DE DATOS CSV ====================

    logger.info("=" * 80)
    logger.info("CARGANDO ARCHIVOS CSV DE GECOM")
    logger.info("=" * 80)
    logger.info("")

    try:
        cargador = CargadorDatos(rutas, logger)
        datos    = cargador.cargar_todos()
    except Exception as e:
        msg = f"Error al cargar datos CSV: {e}"
        logger.error(f"❌ {msg}")
        print(f"\n❌ ERROR: {msg}")
        return 1

    # ==================== PROCESAMIENTO PRINCIPAL ====================

    procesador          = ProcesadorMaestro(rutas, logger)
    detector            = None
    archivos_generados  = []
    archivo_reporte_excel = None
    metricas_volcado    = {}
    metricas_cambios    = {'actualizados': 0, 'errores': 0}
    metricas_altas      = {'insertados': 0, 'ya_existian': 0, 'errores': 0}
    metricas_proveedores = {'insertados': 0, 'actualizados': 0}

    try:
        with AccessConnector(rutas, logger) as db:

            # ── PASO 1: Sincronizar proveedores PRIMERO ───────────────────
            #
            # CRÍTICO: debe hacerse ANTES de detectar_altas().
            # Si el proveedor es nuevo, necesita estar en tbl_Proveedores
            # para que el detector lo incluya en la búsqueda de altas.
            #
            logger.info("=" * 80)
            logger.info("PASO 1: Sincronizando proveedores → tbl_Proveedores")
            logger.info("=" * 80)
            logger.info("")
            metricas_proveedores = db.sincronizar_proveedores(datos['proveedores'])
            logger.info("")

            # ── PASO 2: Obtener IDs de proveedores internacionales ────────
            #
            # Se lee DESPUÉS de sincronizar, para incluir los recién insertados.
            #
            logger.info("Leyendo proveedores internacionales desde tbl_Proveedores...")
            df_prov_access = db.leer_proveedores()
            ids_proveedores_internacionales = (
                df_prov_access['id_proveedor'].dropna().astype(int).tolist()
                if not df_prov_access.empty else []
            )
            logger.info(
                f"  ✓ {len(ids_proveedores_internacionales)} proveedores internacionales "
                f"en tbl_Proveedores"
            )
            logger.info("")

            # ── PASO 3: Cargar maestro desde Access ───────────────────────
            logger.info("=" * 80)
            logger.info("PASO 3: Cargando maestro desde tbl_ProductoProveedor")
            logger.info("=" * 80)
            logger.info("")
            procesador.cargar_maestro_desde_access(db)
            logger.info("")

            procesador.crear_backup()
            logger.info("")

            # ── PASO 4: Actualizar existencias en memoria ─────────────────
            logger.info("=" * 80)
            logger.info("PASO 4: Actualizando existencias...")
            logger.info("=" * 80)
            procesador.actualizar_existencias(datos['existencias'])
            logger.info("")

            # ── PASO 5: Actualizar precios en memoria ─────────────────────
            logger.info("=" * 80)
            logger.info("PASO 5: Actualizando precios...")
            logger.info("=" * 80)
            procesador.actualizar_precios(datos['precios_97'], datos['precios_98'])
            logger.info("")

            # ── PASO 6: Detectar cambios ABM ──────────────────────────────
            #
            # Se pasa la lista de IDs de proveedores desde tbl_Proveedores
            # (ya incluye los proveedores nuevos sincronizados en el paso 1).
            #
            logger.info("=" * 80)
            logger.info("PASO 6: Detección de cambios ABM")
            logger.info("=" * 80)
            logger.info("")

            detector = DetectorCambios(
                procesador.get_maestro(),
                datos['provxart'],
                logger,
            )
            resultados = detector.detectar_todos(
                ids_proveedores_internacionales=ids_proveedores_internacionales
            )
            logger.info("")

            # ── PASO 7: Aplicar cambios ABM → Access + memoria ───────────
            logger.info("=" * 80)
            logger.info("PASO 7: Aplicando cambios ABM → Access + memoria")
            logger.info("=" * 80)
            logger.info("")

            from config.constantes import CAMPOS_MAESTRO, COLUMNAS_PROVXART
            import pandas as pd

            # 7a. Cambios de nombre
            if resultados.get('cambios_nombre') is not None and len(resultados['cambios_nombre']) > 0:
                df_cn = resultados['cambios_nombre']

                df_cambios_access = df_cn[[
                    'id_ProductoProveedor',
                    CAMPOS_MAESTRO['descripcion'],
                    COLUMNAS_PROVXART['descripcion'],
                ]].copy()
                df_cambios_access.columns = [
                    'ID Producto-Proveedor',
                    'Descripción en Maestro',
                    'Descripción en Gecom',
                ]
                metricas_cambios = db.aplicar_cambios_nombre(df_cambios_access)

                # Aplicar al DataFrame en memoria
                df_maestro_mem = procesador.get_maestro()
                for _, row in df_cn.iterrows():
                    id_pp      = row['id_ProductoProveedor']
                    desc_gecom = row[COLUMNAS_PROVXART['descripcion']]
                    mask = df_maestro_mem['id_ProductoProveedor'] == id_pp
                    df_maestro_mem.loc[mask, CAMPOS_MAESTRO['descripcion']] = desc_gecom
                logger.info("  ✔ Descripciones actualizadas en memoria")
            else:
                logger.info("  ℹ No hay cambios de descripción para aplicar")
            logger.info("")

            # 7b. Altas
            if resultados.get('altas') is not None and len(resultados['altas']) > 0:
                metricas_altas = db.insertar_altas(resultados['altas'])

                # Agregar altas al DataFrame en memoria
                df_maestro_mem = procesador.get_maestro()
                df_altas       = resultados['altas']
                filas_nuevas   = []
                ids_en_maestro = set(df_maestro_mem['id_ProductoProveedor'].astype(str))

                for _, row in df_altas.iterrows():
                    id_pp = str(row.get('id_ProductoProveedor', ''))
                    if id_pp not in ids_en_maestro:
                        filas_nuevas.append({
                            'id_ProductoProveedor': id_pp,
                            'codigo_articulo':       str(row.get('Código_limpio', '')),
                            'descripcion_articulo':  str(row.get('Descripción', '')),
                            'id_proveedor':          row.get('id_proveedor'),
                            'ultimo_Precio':         None,
                            'Moneda':                'USD',
                            'exist_Lilis':           None,
                        })
                        ids_en_maestro.add(id_pp)

                if filas_nuevas:
                    df_nuevos = pd.DataFrame(filas_nuevas)
                    procesador.df_maestro = pd.concat(
                        [df_maestro_mem, df_nuevos], ignore_index=True
                    )
                    logger.info(f"  ✔ {len(filas_nuevas)} altas agregadas al maestro en memoria")
            else:
                logger.info("  ℹ No hay altas para insertar")
            logger.info("")

            # ── PASO 8: Generar reportes Excel de control ─────────────────
            logger.info("=" * 80)
            logger.info("PASO 8: Generando reportes de control")
            logger.info("=" * 80)
            logger.info("")

            generador_rep  = GeneradorReportes(rutas, logger)
            archivos_generados = generador_rep.generar_todos(resultados, datos['proveedores'])
            logger.info("")

            # ── PASO 9: Volcar maestro actualizado → Access ───────────────
            logger.info("=" * 80)
            logger.info("PASO 9: Actualizando tbl_ProductoProveedor en Access")
            logger.info("=" * 80)
            logger.info("")
            metricas_volcado = procesador.volcar_a_access(db)
            logger.info("")

        # ── Fuera del context manager: Excel de control del maestro ──────
        logger.info("=" * 80)
        logger.info("GENERANDO EXCEL DE CONTROL DEL MAESTRO")
        logger.info("=" * 80)
        logger.info("")
        archivo_reporte_excel = procesador.guardar_reporte_excel()
        logger.info("")

    except ConnectionError as e:
        msg = f"Error de conexión con Access: {e}"
        logger.error(f"❌ {msg}")
        print(f"\n❌ ERROR: {msg}")
        return 1
    except Exception as e:
        import traceback
        logger.error(f"❌ Error durante el procesamiento: {e}")
        logger.error(traceback.format_exc())
        print(f"\n❌ ERROR: {e}")
        return 1

    # ==================== RESUMEN FINAL ====================

    logger.info("=" * 80)
    logger.info("RESUMEN DE PROCESAMIENTO")
    logger.info("=" * 80)
    logger.info("")

    metricas_procesador = procesador.get_metricas()
    metricas_detector   = detector.get_metricas() if detector else {}

    logger.info("Proveedores:")
    logger.info(f"  Insertados:                   {metricas_proveedores.get('insertados', 0)}")
    logger.info(f"  Actualizados:                 {metricas_proveedores.get('actualizados', 0)}")
    logger.info("")

    logger.info("Actualizaciones al maestro (desde CSVs):")
    logger.info(f"  Existencias actualizadas:     {metricas_procesador['existencias_actualizadas']}")
    logger.info(f"  Precios actualizados:         {metricas_procesador['precios_actualizados']}")
    logger.info("")

    logger.info("Cambios detectados (ABM):")
    logger.info(f"  ALTAS detectadas:             {metricas_detector.get('altas_detectadas', 0)}")
    logger.info(f"  Cambios de nombre detectados: {metricas_detector.get('cambios_nombre_detectados', 0)}")
    logger.info("")

    logger.info("Cambios ABM aplicados en Access:")
    logger.info(f"  Descripciones actualizadas: {metricas_cambios.get('actualizados', 0)}")
    logger.info(f"  Altas insertadas:           {metricas_altas.get('insertados', 0)}")
    logger.info(f"  Altas ya existían:          {metricas_altas.get('ya_existian', 0)}")
    logger.info("")

    logger.info("Sincronización exist+precios en Access:")
    logger.info(f"  Actualizados: {metricas_volcado.get('actualizados', 0)}")
    logger.info(f"  Insertados:   {metricas_volcado.get('insertados', 0)}")
    logger.info(f"  Errores:      {metricas_volcado.get('errores', 0)}")
    logger.info("")

    logger.info("Archivos generados (control/auditoría):")
    if archivo_reporte_excel:
        logger.info(f"  Excel maestro: {archivo_reporte_excel.name}")
    for arch in archivos_generados:
        logger.info(f"  {arch.name}")
    logger.info("")

    # ==================== MENSAJE FINAL EN CONSOLA ====================
    #
    # Solo mostramos en consola el resultado final y las acciones requeridas.
    # El detalle completo queda en el archivo de log.
    #
    n_altas   = metricas_detector.get('altas_detectadas', 0)
    n_cambios = metricas_detector.get('cambios_nombre_detectados', 0)

    print("\n" + "=" * 60)
    print("✔  PROCESO COMPLETADO EXITOSAMENTE")
    print(f"   Existencias actualizadas: {metricas_procesador['existencias_actualizadas']}")
    print(f"   Precios actualizados:     {metricas_procesador['precios_actualizados']}")
    print(f"   Altas insertadas:         {metricas_altas.get('insertados', 0)}")
    print(f"   Cambios de nombre:        {metricas_cambios.get('actualizados', 0)}")

    if n_altas > 0:
        print(f"\n   ⚠  HAY {n_altas} ALTA(S) PARA REVISAR Y COMPLETAR")
        print(f"      Ver: {rutas.reportes_altas}")

    if n_cambios > 0:
        print(f"\n   ⚠  HAY {n_cambios} CAMBIO(S) DE NOMBRE PARA REVISAR")

    print("=" * 60)

    logger.info("=" * 80)
    logger.info("✔ PROCESO COMPLETADO EXITOSAMENTE")
    logger.info("  La base de datos Access quedó actualizada.")
    logger.info("  Los Excel generados son solo reportes de control.")
    logger.info("=" * 80)
    logger.info("")

    log_auditoria(
        "PROCESO_COMPLETO",
        {
            'timestamp':           datetime.now().isoformat(),
            'metricas_procesador': metricas_procesador,
            'metricas_detector':   metricas_detector,
            'metricas_access':     metricas_volcado,
            'archivos_generados':  [str(f) for f in archivos_generados],
            'excel_control':       str(archivo_reporte_excel) if archivo_reporte_excel else '',
        }
    )

    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠  Proceso interrumpido por el usuario")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
