"""
constants.py — Constantes globales del juego Twixt.

Define los valores de las celdas del tablero, los movimientos de salto
de caballo y los diccionarios de representación visual/textual.
"""

# ─────────────────────────────────────────────────────────────
# VALORES DE CELDA
# ─────────────────────────────────────────────────────────────
EMPTY = 0
RED   = 1   # Conecta fila 0 ↔ fila N-1  (Norte-Sur)
BLU   = 2   # Conecta col 0 ↔ col N-1    (Oeste-Este)

# ─────────────────────────────────────────────────────────────
# MOVIMIENTOS DE CABALLO
# ─────────────────────────────────────────────────────────────
# Los 8 saltos de caballo posibles para formar puentes
KNIGHT_MOVES = [
    (-2, -1), (-2, 1),
    (-1, -2), (-1, 2),
    ( 1, -2), ( 1, 2),
    ( 2, -1), ( 2, 1),
]

# ─────────────────────────────────────────────────────────────
# DICCIONARIOS DE REPRESENTACIÓN
# ─────────────────────────────────────────────────────────────
COLOR_NAME = {RED: "ROJO", BLU: "AZUL"}
COLOR_CHAR = {EMPTY: "·", RED: "R", BLU: "B"}
COLOR_GOAL = {RED: "Norte↔Sur (filas)", BLU: "Oeste↔Este (columnas)"}
