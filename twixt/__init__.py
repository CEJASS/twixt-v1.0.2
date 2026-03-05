"""
twixt — Paquete principal del motor de juego Twixt.

Re-exporta todas las clases, constantes y funciones públicas
para acceso directo: `from twixt import TwixtGame, MinimaxAI, ...`
"""

# Constantes del juego
from .constants import EMPTY, RED, BLU, KNIGHT_MOVES
from .constants import COLOR_NAME, COLOR_CHAR, COLOR_GOAL

# Funciones de geometría
from .geometry import cross2d, segments_cross

# Clase principal del juego
from .game import TwixtGame

# Función de evaluación heurística
from .heuristic import evaluate

# Agente IA
from .ai import MinimaxAI

# Interfaz de consola
from .console import play_console, demo_ai_vs_ai, parse_input

__all__ = [
    # Constantes
    "EMPTY", "RED", "BLU", "KNIGHT_MOVES",
    "COLOR_NAME", "COLOR_CHAR", "COLOR_GOAL",
    # Geometría
    "cross2d", "segments_cross",
    # Juego
    "TwixtGame",
    # Heurística
    "evaluate",
    # IA
    "MinimaxAI",
    # Consola
    "play_console", "demo_ai_vs_ai", "parse_input",
]
