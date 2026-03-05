"""
game.py — Clase principal del juego Twixt.

Gestiona el estado completo de una partida: tablero, puentes, grafo
de conexiones, historial y detección de victoria mediante BFS.
"""

from collections import deque
from typing import Optional

from .constants import EMPTY, RED, BLU, KNIGHT_MOVES, COLOR_CHAR
from .geometry import segments_cross


class TwixtGame:
    """
    Gestiona el estado completo de una partida de Twixt.

    Atributos principales:
        n        : tamaño del tablero (n×n)
        board    : matriz n×n con valores EMPTY/RED/BLU
        bridges  : dict {color: set of frozenset({(r1,c1),(r2,c2)})}
                   almacena los puentes activos
        graph    : dict {color: dict{pos: [vecinos]}}  grafo de conexiones
        turn     : jugador actual (RED o BLU)
    """

    def __init__(self, n: int = 12):
        """
        Inicializa una partida de Twixt.

        Parámetros:
            n: tamaño del tablero (mínimo 6).

        Raises:
            ValueError: si n < 6.
        """
        if n < 6:
            raise ValueError("El tablero debe ser de al menos 6×6")
        self.n = n
        self.board   = [[EMPTY] * n for _ in range(n)]
        self.bridges = {RED: set(), BLU: set()}
        self.graph   = {RED: {}, BLU: {}}
        self.turn    = RED
        self.history = []          # lista de movimientos para deshacer
        self.winner  = None

    # ── Validación de movimientos ──────────────────────────────

    def _is_corner(self, r: int, c: int) -> bool:
        """Retorna True si (r,c) es una esquina del tablero (zona prohibida)."""
        n = self.n
        return (r, c) in {(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)}

    def is_legal(self, r: int, c: int, color: Optional[int] = None) -> bool:
        """
        Devuelve True si la celda (r,c) es un movimiento legal.

        Parámetros:
            r: fila de la celda.
            c: columna de la celda.
            color: jugador que intenta colocar (por defecto, el turno actual).

        Retorna:
            True si el movimiento es válido.
        """
        if color is None:
            color = self.turn
        n = self.n
        # Fuera de rango
        if not (0 <= r < n and 0 <= c < n):
            return False
        # Esquinas prohibidas
        if self._is_corner(r, c):
            return False
        # Celda ocupada
        if self.board[r][c] != EMPTY:
            return False
        # RED no puede jugar en las filas 0 y n-1 (son sus "metas")
        # BLU no puede jugar en las cols 0 y n-1 (son sus "metas")
        if color == RED and (r == 0 or r == n - 1):
            return False
        if color == BLU and (c == 0 or c == n - 1):
            return False
        return True

    def legal_moves(self, color: Optional[int] = None) -> list:
        """
        Retorna todos los movimientos legales para `color`.

        Parámetros:
            color: jugador a consultar (por defecto, el turno actual).

        Retorna:
            Lista de tuplas (r, c) con posiciones legales.
        """
        if color is None:
            color = self.turn
        return [(r, c) for r in range(self.n)
                       for c in range(self.n)
                       if self.is_legal(r, c, color)]

    # ── Gestión de puentes ─────────────────────────────────────

    def _find_new_bridges(self, r: int, c: int, color: int) -> list:
        """
        Encuentra todas las clavijas propias que forman puente con (r,c).

        Parámetros:
            r, c: posición de la clavija recién colocada.
            color: color de la clavija.

        Retorna:
            Lista de tuplas (nr, nc, bridge) con las nuevas conexiones.
        """
        new_bridges = []
        for dr, dc in KNIGHT_MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.n and 0 <= nc < self.n:
                if self.board[nr][nc] == color:
                    bridge = frozenset({(r, c), (nr, nc)})
                    if bridge not in self.bridges[color]:
                        # Verificar que el puente no cruza otro puente enemigo
                        if not self._bridge_blocked(r, c, nr, nc, color):
                            new_bridges.append((nr, nc, bridge))
        return new_bridges

    def _bridge_blocked(self, r1: int, c1: int,
                        r2: int, c2: int, color: int) -> bool:
        """
        Comprueba si el segmento de puente (r1,c1)-(r2,c2) cruza algún puente
        del adversario. Usa intersección geométrica de segmentos.

        Parámetros:
            r1, c1, r2, c2: coordenadas del puente propuesto.
            color: color del jugador que propone el puente.

        Retorna:
            True si el puente está bloqueado por un puente enemigo.
        """
        enemy = BLU if color == RED else RED
        for b in self.bridges[enemy]:
            pts = list(b)
            a1, a2 = pts[0], pts[1]
            if segments_cross(r1, c1, r2, c2, a1[0], a1[1], a2[0], a2[1]):
                return True
        return False

    def _add_to_graph(self, pos: tuple, neighbor: tuple, color: int):
        """
        Agrega una arista bidireccional al grafo de puentes de `color`.

        Parámetros:
            pos: posición de una clavija.
            neighbor: posición de la clavija conectada.
            color: color del jugador.
        """
        if pos not in self.graph[color]:
            self.graph[color][pos] = []
        if neighbor not in self.graph[color]:
            self.graph[color][neighbor] = []
        if neighbor not in self.graph[color][pos]:
            self.graph[color][pos].append(neighbor)
        if pos not in self.graph[color][neighbor]:
            self.graph[color][neighbor].append(pos)

    # ── Aplicar / deshacer movimientos ─────────────────────────

    def make_move(self, r: int, c: int) -> bool:
        """
        Coloca una clavija en (r,c) para el jugador actual.
        Actualiza puentes, grafo y detecta victoria.

        Parámetros:
            r: fila donde colocar la clavija.
            c: columna donde colocar la clavija.

        Retorna:
            True si el movimiento fue legal y se ejecutó.
        """
        color = self.turn
        if not self.is_legal(r, c, color):
            return False

        self.board[r][c] = color
        added_bridges = []

        # Detectar y agregar puentes nuevos
        for nr, nc, bridge in self._find_new_bridges(r, c, color):
            self.bridges[color].add(bridge)
            self._add_to_graph((r, c), (nr, nc), color)
            added_bridges.append((bridge, (nr, nc)))

        # También agregar el nodo al grafo (sin vecinos aún)
        if (r, c) not in self.graph[color]:
            self.graph[color][(r, c)] = []

        self.history.append({
            'pos':     (r, c),
            'color':   color,
            'bridges': added_bridges,
        })

        # Comprobar victoria
        if self._check_win(color):
            self.winner = color

        self.turn = BLU if color == RED else RED
        return True

    def undo_move(self):
        """Deshace el último movimiento, restaurando el estado completo."""
        if not self.history:
            return
        last = self.history.pop()
        r, c   = last['pos']
        color  = last['color']

        # Quitar clavija
        self.board[r][c] = EMPTY
        self.winner = None
        self.turn   = color

        # Quitar puentes añadidos
        for bridge, neighbor in last['bridges']:
            self.bridges[color].discard(bridge)
            if (r, c) in self.graph[color]:
                self.graph[color][(r, c)] = [
                    v for v in self.graph[color][(r, c)] if v != neighbor
                ]
            if neighbor in self.graph[color]:
                self.graph[color][neighbor] = [
                    v for v in self.graph[color][neighbor] if v != (r, c)
                ]

        # Limpiar nodo si quedó vacío
        if (r, c) in self.graph[color] and not self.graph[color][(r, c)]:
            del self.graph[color][(r, c)]

    # ── Detección de victoria (BFS) ────────────────────────────

    def _check_win(self, color: int) -> bool:
        """
        BFS sobre el grafo de puentes para verificar si `color` tiene un camino
        continuo entre sus dos bordes.
          RED: fila 0 → fila n-1
          BLU: col 0  → col n-1

        Parámetros:
            color: jugador a verificar.

        Retorna:
            True si el jugador ha formado un camino ganador.
        """
        g = self.graph[color]
        n = self.n

        if color == RED:
            starts = [p for p in g if p[0] == 0]
            goal   = lambda p: p[0] == n - 1
        else:
            starts = [p for p in g if p[1] == 0]
            goal   = lambda p: p[1] == n - 1

        if not starts:
            return False

        visited = set()
        queue   = deque(starts)
        visited.update(starts)

        while queue:
            pos = queue.popleft()
            if goal(pos):
                return True
            for nb in g.get(pos, []):
                if nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
        return False

    # ── Utilidades ─────────────────────────────────────────────

    def is_terminal(self) -> bool:
        """Retorna True si la partida ha terminado (victoria o sin movimientos)."""
        return self.winner is not None or not self.legal_moves()

    def clone(self):
        """
        Copia eficiente del estado (para uso en minimax).

        Retorna:
            Nueva instancia de TwixtGame con el mismo estado,
            sin copiar el historial.
        """
        g = TwixtGame.__new__(TwixtGame)
        g.n       = self.n
        g.board   = [row[:] for row in self.board]
        g.bridges = {RED: set(self.bridges[RED]),
                     BLU: set(self.bridges[BLU])}
        g.graph   = {
            RED: {k: list(v) for k, v in self.graph[RED].items()},
            BLU: {k: list(v) for k, v in self.graph[BLU].items()},
        }
        g.turn    = self.turn
        g.history = []          # no necesitamos historial en clones
        g.winner  = self.winner
        return g

    # ── Visualización ──────────────────────────────────────────

    def display(self):
        """Muestra el tablero en consola con coordenadas y bordes de cada color."""
        n = self.n
        print()
        # Encabezado de columnas
        print("    " + "  ".join(f"{c:2d}" for c in range(n)))
        print("    " + "───" * n)
        for r in range(n):
            row_str = f"{r:2d} │"
            for c in range(n):
                cell = self.board[r][c]
                row_str += f"  {COLOR_CHAR[cell]}"
            # Marcar bordes de RED con indicador
            if r == 0 or r == n - 1:
                row_str += "  ← RED"
            print(row_str)
        print()
        print("    BLU: col 0 (izq) ↔ col N-1 (der)")
        print("    RED: fila 0 (arr) ↔ fila N-1 (aba)")
        print()
