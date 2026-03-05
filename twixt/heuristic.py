"""
heuristic.py — Función de evaluación heurística para Twixt.

Evalúa un estado del juego desde la perspectiva de un jugador combinando
progreso BFS hacia el borde opuesto, cantidad de puentes, clavijas y
conectividad del grafo.
"""

import math
from collections import deque

from .constants import RED, BLU
from .game import TwixtGame


def evaluate(game: TwixtGame, color: int) -> float:
    """
    Función de evaluación heurística para el estado `game` desde la
    perspectiva de `color`.

    Componentes:
      1. Victoria/Derrota inmediata  (+/-∞)
      2. Distancia BFS al borde opuesto  (menor = mejor)
      3. Cantidad y calidad de puentes formados
      4. Conectividad de los componentes del grafo propio

    Parámetros:
        game: estado actual de la partida.
        color: jugador desde cuya perspectiva se evalúa.

    Retorna:
        Score numérico (mayor = mejor para `color`).
    """
    if game.winner == color:
        return math.inf
    if game.winner is not None:
        return -math.inf

    enemy = BLU if color == RED else RED
    n     = game.n

    score = 0.0

    # ── 1. Progreso hacia el borde opuesto (BFS sobre puentes) ─
    score += _bfs_progress(game, color) * 10.0
    score -= _bfs_progress(game, enemy) * 10.0

    # ── 2. Cantidad de puentes ─────────────────────────────────
    score += len(game.bridges[color]) * 2.0
    score -= len(game.bridges[enemy]) * 2.0

    # ── 3. Cantidad de clavijas ────────────────────────────────
    own_pegs   = sum(1 for r in range(n) for c in range(n)
                     if game.board[r][c] == color)
    enemy_pegs = sum(1 for r in range(n) for c in range(n)
                     if game.board[r][c] == enemy)
    score += own_pegs * 0.5
    score -= enemy_pegs * 0.5

    # ── 4. Tamaño del componente conectado más grande ──────────
    score += _largest_component(game, color) * 1.5
    score -= _largest_component(game, enemy) * 1.5

    return score


def _bfs_progress(game: TwixtGame, color: int) -> float:
    """
    Calcula cuánto ha avanzado `color` hacia su borde opuesto.

    El avance se mide como la profundidad máxima alcanzada en BFS
    sobre el grafo de puentes, normalizada por n.

    Parámetros:
        game: estado actual de la partida.
        color: jugador a evaluar.

    Retorna:
        Valor en [0, 1]: 1.0 = victoria.
    """
    g = game.graph[color]
    n = game.n

    if not g:
        return 0.0

    if color == RED:
        starts   = [p for p in g if p[0] == 0]
        progress = lambda p: p[0]
        maximum  = n - 1
    else:
        starts   = [p for p in g if p[1] == 0]
        progress = lambda p: p[1]
        maximum  = n - 1

    if not starts:
        # Sin clavija en el borde inicial → usar la clavija más avanzada
        if color == RED:
            best = max((p[0] for p in g), default=0)
        else:
            best = max((p[1] for p in g), default=0)
        return best / maximum if maximum else 0.0

    visited  = set()
    queue    = deque(starts)
    visited.update(starts)
    max_prog = 0

    while queue:
        pos = queue.popleft()
        max_prog = max(max_prog, progress(pos))
        for nb in g.get(pos, []):
            if nb not in visited:
                visited.add(nb)
                queue.append(nb)

    return max_prog / maximum if maximum else 0.0


def _largest_component(game: TwixtGame, color: int) -> int:
    """
    Calcula el tamaño del componente conectado más grande en el grafo
    de `color`.

    Parámetros:
        game: estado actual de la partida.
        color: jugador a evaluar.

    Retorna:
        Entero con el número de nodos del componente más grande.
    """
    g       = game.graph[color]
    visited = set()
    largest = 0

    for start in g:
        if start in visited:
            continue
        size  = 0
        queue = deque([start])
        visited.add(start)
        while queue:
            pos = queue.popleft()
            size += 1
            for nb in g.get(pos, []):
                if nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
        largest = max(largest, size)
    return largest
