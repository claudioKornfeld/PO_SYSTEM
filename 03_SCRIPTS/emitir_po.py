#!/usr/bin/env python3
"""
Script de Emisión de Purchase Orders
Punto de entrada para el flujo de generación de POs.

Uso:
    py emitir_po.py
"""

import sys
from pathlib import Path

# Agregar el directorio de scripts al path
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

from config import get_rutas
from utils import get_logger
from core.generador_po import GeneradorPO
from core.ventana_po import VentanaPO


def main():
    try:
        rutas  = get_rutas()
        logger = get_logger('EmitirPO')
    except Exception as e:
        print(f"Error al inicializar sistema: {e}")
        print("Verifique que los archivos de configuración existan en 10_CONFIG/")
        return 1

    logger.info("=" * 60)
    logger.info("EMISIÓN DE PURCHASE ORDER — Lilis S.A.")
    logger.info("=" * 60)

    # Verificar que la BD Access esté disponible
    from utils.access_connector import AccessConnector
    try:
        with AccessConnector(rutas, logger) as db:
            db.leer_proveedores()
    except Exception as e:
        print(f"\nNo se puede conectar a la Base de Datos Access:\n{e}")
        print("Ejecute primero py main_proceso_po.py para inicializar la BD.")
        return 1

    # Lanzar interfaz
    generador = GeneradorPO(rutas, logger)
    ventana   = VentanaPO(generador)
    ventana.ejecutar()

    return 0


if __name__ == "__main__":
    sys.exit(main())
