"""
╔══════════════════════════════════════════════════════════════╗
║              TWIXT - AGENTE INTELIGENTE CON MINIMAX          ║
║         Tablero NxN | Minimax + Poda Alfa-Beta | BFS         ║
╚══════════════════════════════════════════════════════════════╝

Punto de entrada principal. Toda la lógica reside en el paquete `twixt/`.

Uso:
    python twixt_game.py          # Partida Humano vs IA
    python twixt_game.py demo 8 2 # Demo IA vs IA (tablero 8×8, prof. 2)
"""

import sys
from twixt import play_console, demo_ai_vs_ai

# ── Re-exportar para compatibilidad con imports existentes ────
from twixt import (
    TwixtGame, MinimaxAI, evaluate,
    RED, BLU, EMPTY,
    COLOR_NAME, COLOR_CHAR, COLOR_GOAL,
    KNIGHT_MOVES,
)


# ─────────────────────────────────────────────────────────────
# PUNTO DE ENTRADA
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        n     = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        depth = int(sys.argv[3]) if len(sys.argv) > 3 else 2
        demo_ai_vs_ai(n, depth)
    else:
        play_console()
