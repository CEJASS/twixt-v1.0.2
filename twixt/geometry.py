"""
geometry.py — Funciones de geometría para detección de cruce de segmentos.

Se usa para verificar si un puente de un color cruza por encima
de un puente del color adversario. Basado en el producto cruzado 2D.
"""


def cross2d(ox: float, oy: float, ax: float, ay: float,
            bx: float, by: float) -> float:
    """
    Calcula el producto cruzado 2D del vector (OA) × (OB).

    Parámetros:
        ox, oy: coordenadas del punto de origen O.
        ax, ay: coordenadas del punto A.
        bx, by: coordenadas del punto B.

    Retorna:
        Valor positivo si B está a la izquierda de OA,
        negativo si está a la derecha, 0 si son colineales.
    """
    return (ax - ox) * (by - oy) - (ay - oy) * (bx - ox)


def segments_cross(r1: int, c1: int, r2: int, c2: int,
                   r3: int, c3: int, r4: int, c4: int) -> bool:
    """
    Determina si los segmentos (p1-p2) y (p3-p4) se cruzan estrictamente
    (sin considerar extremos compartidos).

    Parámetros:
        r1, c1, r2, c2: coordenadas del primer segmento.
        r3, c3, r4, c4: coordenadas del segundo segmento.

    Retorna:
        True si los segmentos se intersectan en un punto interior.
    """
    d1 = cross2d(r3, c3, r4, c4, r1, c1)
    d2 = cross2d(r3, c3, r4, c4, r2, c2)
    d3 = cross2d(r1, c1, r2, c2, r3, c3)
    d4 = cross2d(r1, c1, r2, c2, r4, c4)

    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and \
       ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True
    return False
