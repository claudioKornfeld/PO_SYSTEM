#!/usr/bin/env python3
"""
Módulo de Limpieza y Transformación de Datos
Funciones para limpiar y formatear datos de archivos de entrada
"""

import pandas as pd
from config.constantes import LONGITUD_CODIGO, FORMATO_PRECIO_EUROPEO


def limpiar_codigo(codigo):
    """
    Convierte código a string sin decimales y rellena con ceros
    
    Args:
        codigo: Código del producto (puede ser int, float, str o None)
    
    Returns:
        str: Código limpio con 5 dígitos (ej: "01001") o None si inválido
    
    Ejemplos:
        >>> limpiar_codigo(1001)
        '01001'
        >>> limpiar_codigo(1001.0)
        '01001'
        >>> limpiar_codigo('1001')
        '01001'
        >>> limpiar_codigo(None)
        None
    """
    if pd.isna(codigo):
        return None
    
    try:
        # Convertir a string sin decimales
        if isinstance(codigo, (int, float)):
            codigo_str = str(int(float(codigo)))
        else:
            codigo_str = str(codigo).strip()
        
        # Rellenar con ceros a la izquierda hasta LONGITUD_CODIGO dígitos
        return codigo_str.zfill(LONGITUD_CODIGO)
    
    except (ValueError, TypeError):
        return None


def limpiar_precio(precio_str):
    """
    Convierte string de precio con formato europeo a float
    
    Formato europeo: 1.650,00 (punto para miles, coma para decimales)
    
    Args:
        precio_str: Precio como string, int o float
    
    Returns:
        float: Precio como número decimal o None si inválido
    
    Ejemplos:
        >>> limpiar_precio('1.650,00')
        1650.0
        >>> limpiar_precio('650,50')
        650.5
        >>> limpiar_precio(1650)
        1650.0
        >>> limpiar_precio(None)
        None
    """
    if pd.isna(precio_str):
        return None
    
    # Si ya es numérico, retornar como float
    if isinstance(precio_str, (int, float)):
        return float(precio_str)
    
    try:
        # Convertir a string y limpiar espacios
        precio_clean = str(precio_str).strip()
        
        if FORMATO_PRECIO_EUROPEO:
            # Reemplazar punto (separador miles) por nada
            # Reemplazar coma (separador decimal) por punto
            precio_clean = precio_clean.replace('.', '').replace(',', '.')
        
        return float(precio_clean)
    
    except (ValueError, TypeError):
        return None


def limpiar_existencia(existencia_str):
    """
    Convierte string de existencia con formato europeo a float
    
    Formato: 2.359,00 (punto para miles, coma para decimales)
    
    Args:
        existencia_str: Existencia como string, int o float
    
    Returns:
        float: Existencia como número decimal o None si inválido
    
    Ejemplos:
        >>> limpiar_existencia('2.359,00')
        2359.0
        >>> limpiar_existencia('100,50')
        100.5
        >>> limpiar_existencia(100)
        100.0
    """
    if pd.isna(existencia_str):
        return None
    
    # Si ya es numérico, retornar como float
    if isinstance(existencia_str, (int, float)):
        return float(existencia_str)
    
    try:
        # Convertir a string y limpiar espacios
        exist_clean = str(existencia_str).strip()
        
        # Si está vacío después de limpiar, retornar None
        if not exist_clean:
            return None
        
        # Reemplazar punto (separador miles) por nada
        # Reemplazar coma (separador decimal) por punto
        exist_clean = exist_clean.replace('.', '').replace(',', '.')
        
        return float(exist_clean)
    
    except (ValueError, TypeError):
        return None


def crear_id_producto_proveedor(codigo, id_proveedor):
    """
    Crea el identificador único producto-proveedor
    
    Args:
        codigo: Código del producto
        id_proveedor: ID del proveedor
    
    Returns:
        str: ID en formato "codigo-proveedor" (ej: "01001-805") o None si inválido
    
    Ejemplos:
        >>> crear_id_producto_proveedor('01001', 805)
        '01001-805'
        >>> crear_id_producto_proveedor(1001, 805)
        '01001-805'
        >>> crear_id_producto_proveedor(None, 805)
        None
    """
    # Limpiar código
    codigo_limpio = limpiar_codigo(codigo)
    
    # Validar que ambos valores existan
    if pd.isna(codigo_limpio) or pd.isna(id_proveedor):
        return None
    
    try:
        # Asegurar que id_proveedor sea entero
        id_prov = int(float(id_proveedor))
        return f"{codigo_limpio}-{id_prov}"
    
    except (ValueError, TypeError):
        return None


def normalizar_texto(texto):
    """
    Normaliza texto para comparaciones (mayúsculas, sin espacios extra)
    
    Args:
        texto: Texto a normalizar
    
    Returns:
        str: Texto normalizado o None si inválido
    
    Ejemplos:
        >>> normalizar_texto('  Producto Test  ')
        'PRODUCTO TEST'
        >>> normalizar_texto('producto   con   espacios')
        'PRODUCTO CON ESPACIOS'
    """
    if pd.isna(texto):
        return None
    
    try:
        # Convertir a string, strip, upper y reducir espacios múltiples
        texto_norm = str(texto).strip().upper()
        # Reemplazar múltiples espacios por uno solo
        texto_norm = ' '.join(texto_norm.split())
        return texto_norm
    
    except (ValueError, TypeError):
        return None


def validar_codigo(codigo):
    """
    Valida que un código sea válido (5 dígitos numéricos)
    
    Args:
        codigo: Código a validar
    
    Returns:
        bool: True si el código es válido
    """
    codigo_limpio = limpiar_codigo(codigo)
    
    if codigo_limpio is None:
        return False
    
    # Verificar que tenga la longitud correcta y sea numérico
    return len(codigo_limpio) == LONGITUD_CODIGO and codigo_limpio.isdigit()


def validar_precio(precio):
    """
    Valida que un precio sea válido (numérico > 0)
    
    Args:
        precio: Precio a validar
    
    Returns:
        bool: True si el precio es válido
    """
    from config.constantes import PRECIO_MAXIMO
    
    precio_limpio = limpiar_precio(precio)
    
    if precio_limpio is None:
        return False
    
    # Verificar que sea mayor a 0 y menor al máximo
    return 0 < precio_limpio <= PRECIO_MAXIMO


def validar_existencia(existencia):
    """
    Valida que una existencia sea válida (numérico >= 0)
    
    Args:
        existencia: Existencia a validar
    
    Returns:
        bool: True si la existencia es válida
    """
    exist_limpia = limpiar_existencia(existencia)
    
    if exist_limpia is None:
        return False
    
    # Verificar que sea mayor o igual a 0
    return exist_limpia >= 0


if __name__ == "__main__":
    # Tests del módulo
    print("Probando funciones de limpieza:")
    print()
    
    # Test limpiar_codigo
    print("limpiar_codigo:")
    print(f"  1001 -> {limpiar_codigo(1001)}")
    print(f"  1001.0 -> {limpiar_codigo(1001.0)}")
    print(f"  '1001' -> {limpiar_codigo('1001')}")
    print(f"  None -> {limpiar_codigo(None)}")
    print()
    
    # Test limpiar_precio
    print("limpiar_precio:")
    print(f"  '1.650,00' -> {limpiar_precio('1.650,00')}")
    print(f"  '650,50' -> {limpiar_precio('650,50')}")
    print(f"  1650 -> {limpiar_precio(1650)}")
    print(f"  None -> {limpiar_precio(None)}")
    print()
    
    # Test crear_id_producto_proveedor
    print("crear_id_producto_proveedor:")
    print(f"  ('01001', 805) -> {crear_id_producto_proveedor('01001', 805)}")
    print(f"  (1001, 805) -> {crear_id_producto_proveedor(1001, 805)}")
    print(f"  (None, 805) -> {crear_id_producto_proveedor(None, 805)}")
    print()
    
    # Test normalizar_texto
    print("normalizar_texto:")
    print(f"  '  Producto Test  ' -> {normalizar_texto('  Producto Test  ')}")
    print(f"  'producto   con   espacios' -> {normalizar_texto('producto   con   espacios')}")
    print()
    
    # Test validaciones
    print("validar_codigo:")
    print(f"  '01001' -> {validar_codigo('01001')}")
    print(f"  '123' -> {validar_codigo('123')}")
    print(f"  'ABCDE' -> {validar_codigo('ABCDE')}")
    print()
    
    print("validar_precio:")
    print(f"  100.5 -> {validar_precio(100.5)}")
    print(f"  -50 -> {validar_precio(-50)}")
    print(f"  0 -> {validar_precio(0)}")
