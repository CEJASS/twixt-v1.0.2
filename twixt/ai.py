"""
ai.py — Agente IA basado en Minimax con poda Alfa-Beta.

Implementa Iterative Deepening, Beam Search y ordenamiento heurístico
de movimientos para optimizar la búsqueda en el árbol de juego.
"""

import math
import time
from typing import Optional

from .constants import RED, BLU
from .game import TwixtGame
from .heuristic import evaluate


class MinimaxAI:
    """
    Agente IA basado en Minimax con poda Alfa-Beta.

    Parámetros:
        color      : color que controla el agente (RED o BLU)
        max_depth  : profundidad máxima de búsqueda
        beam_width : si > 0, aplica Beam Search para reducir ramificación
                     (solo considera los `beam_width` mejores movimientos)
        time_limit : límite de tiempo en segundos (0 = sin límite)
    """

    def __init__(self, color: int, max_depth: int = 3,
                 beam_width: int = 12, time_limit: float = 5.0):
        """
        Inicializa el agente IA.

        Parámetros:
            color: color que controla el agente.
            max_depth: profundidad máxima de búsqueda (1-5).
            beam_width: número máximo de candidatos por capa.
            time_limit: límite de tiempo en segundos.
        """
        self.color      = color
        self.max_depth  = max_depth
        self.beam_width = beam_width
        self.time_limit = time_limit
        self.nodes_visited = 0
        self._start_time   = 0.0

    def choose_move(self, game: TwixtGame) -> Optional[tuple]:
        """
        Selecciona el mejor movimiento para el estado actual del juego.
        Usa Iterative Deepening + Alfa-Beta para respetar el límite de tiempo.

        Parámetros:
            game: estado actual de la partida.

        Retorna:
            Tupla (r, c) con la mejor posición, o None si no hay movimientos.
        """
        self._start_time   = time.time()
        self.nodes_visited = 0

        moves = self._ordered_moves(game, self.color)
        if not moves:
            return None

        best_move  = moves[0]
        best_score = -math.inf

        # Iterative Deepening
        for depth in range(1, self.max_depth + 1):
            if self._time_up():
                break

            score, move = self._root_search(game, depth)
            if move is not None:
                best_move  = move
                best_score = score

            # Poda temprana si encontramos victoria segura
            if best_score == math.inf:
                break

        elapsed = time.time() - self._start_time
        print(f"  [IA] Nodos evaluados: {self.nodes_visited:,} | "
              f"Profundidad: {depth} | Tiempo: {elapsed:.2f}s | "
              f"Score: {best_score:.1f}")
        return best_move

    def _root_search(self, game: TwixtGame, depth: int):
        """
        Primera capa de Minimax (maximizador).

        Parámetros:
            game: estado actual del juego.
            depth: profundidad máxima de búsqueda restante.

        Retorna:
            Tupla (best_score, best_move).
        """
        alpha = -math.inf
        beta  =  math.inf
        best_move  = None
        best_score = -math.inf

        moves = self._ordered_moves(game, self.color)

        for move in moves:
            if self._time_up():
                break
            g2 = game.clone()
            g2.make_move(*move)
            score = self._minimax(g2, depth - 1, alpha, beta, False)
            if score > best_score:
                best_score = score
                best_move  = move
            alpha = max(alpha, score)

        return best_score, best_move

    def _minimax(self, game: TwixtGame, depth: int,
                 alpha: float, beta: float, maximizing: bool) -> float:
        """
        Minimax con poda Alfa-Beta.

        La poda alfa-beta elimina ramas que no pueden influir en la decisión final:
          - Poda β (beta cutoff): el maximizador ya encontró algo mejor que lo que
            el minimizador permitiría → se abandona la rama.
          - Poda α (alpha cutoff): el minimizador ya encontró algo peor que lo que
            el maximizador garantiza → se abandona la rama.
        En un tablero de Twixt, esto puede reducir el espacio de búsqueda de
        O(b^d) a O(b^(d/2)), donde b≈100 (movimientos) y d=profundidad.

        Parámetros:
            game: estado del juego (clon).
            depth: profundidad restante.
            alpha: mejor valor garantizado por el maximizador.
            beta: mejor valor garantizado por el minimizador.
            maximizing: True si es turno del maximizador.

        Retorna:
            Score del nodo evaluado.
        """
        self.nodes_visited += 1

        if game.is_terminal() or depth == 0:
            return evaluate(game, self.color)

        if self._time_up():
            return evaluate(game, self.color)

        current_color = game.turn
        moves = self._ordered_moves(game, current_color)

        if maximizing:
            value = -math.inf
            for move in moves:
                g2 = game.clone()
                g2.make_move(*move)
                value = max(value, self._minimax(g2, depth - 1, alpha, beta, False))
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # ← Poda β
            return value
        else:
            value = math.inf
            for move in moves:
                g2 = game.clone()
                g2.make_move(*move)
                value = min(value, self._minimax(g2, depth - 1, alpha, beta, True))
                beta = min(beta, value)
                if alpha >= beta:
                    break  # ← Poda α
            return value

    def _ordered_moves(self, game: TwixtGame, color: int) -> list:
        """
        Genera movimientos ordenados por heurística para mejorar la poda.
        Aplica Beam Search si beam_width > 0.

        Estrategia de ordenamiento:
          1. Movimientos cerca de clavijas propias (distancia de caballo)
          2. Movimientos en la dirección del progreso
          3. Movimientos generales restantes

        Parámetros:
            game: estado actual del juego.
            color: jugador para el cual generar movimientos.

        Retorna:
            Lista ordenada de tuplas (r, c).
        """
        all_moves = game.legal_moves(color)
        if not all_moves:
            return []

        # Filtrar movimientos "near" a clavijas ya colocadas
        own_positions = {(r, c) for r in range(game.n)
                                for c in range(game.n)
                                if game.board[r][c] == color}

        def move_priority(pos):
            """
            Calcula la prioridad de un movimiento según cercanía
            a clavijas propias y progreso hacia el borde.

            Parámetros:
                pos: tupla (r, c) del movimiento candidato.

            Retorna:
                Tupla de prioridad para ordenamiento (menor = mejor).
            """
            r, c = pos
            # Prioridad 1: cerca de clavijas propias (radio 3)
            near = any(abs(r - pr) <= 3 and abs(c - pc) <= 3
                       for pr, pc in own_positions)
            # Prioridad 2: progreso hacia el borde
            if color == RED:
                progress = r  # RED avanza en filas
            else:
                progress = c  # BLU avanza en columnas
            return (0 if near else 1, -progress)

        all_moves.sort(key=move_priority)

        # Beam Search: solo los mejores `beam_width` candidatos
        if self.beam_width > 0 and len(all_moves) > self.beam_width:
            all_moves = all_moves[:self.beam_width]

        return all_moves

    def _time_up(self) -> bool:
        """Retorna True si se ha excedido el límite de tiempo."""
        if self.time_limit <= 0:
            return False
        return (time.time() - self._start_time) >= self.time_limit
