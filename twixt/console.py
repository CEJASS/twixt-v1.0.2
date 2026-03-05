"""
console.py — Interfaz de consola para Twixt.

Contiene el bucle de juego Humano vs IA, el modo demo IA vs IA
y las funciones de presentación visual en la terminal.
"""

from .constants import RED, BLU, COLOR_NAME
from .game import TwixtGame
from .ai import MinimaxAI


def parse_input(text: str, n: int):
    """
    Parsea entrada 'fila columna' o 'r,c' del usuario.

    Parámetros:
        text: texto ingresado por el usuario.
        n: tamaño del tablero (para referencia futura de validación).

    Retorna:
        Tupla (r, c) si el formato es válido, None en caso contrario.
    """
    text = text.strip().replace(',', ' ')
    parts = text.split()
    if len(parts) != 2:
        return None
    try:
        r, c = int(parts[0]), int(parts[1])
        return (r, c)
    except ValueError:
        return None


def print_banner():
    """Muestra el banner decorativo del juego en la consola."""
    print("""
╔══════════════════════════════════════════════════════════╗
║                   ♟  T W I X T  ♟                       ║
║          Agente Inteligente – Minimax + Alfa-Beta        ║
╚══════════════════════════════════════════════════════════╝
""")


def print_rules(n: int):
    """
    Muestra las reglas del juego en la consola.

    Parámetros:
        n: tamaño del tablero.
    """
    print(f"  Tablero: {n}×{n}")
    print("  ─────────────────────────────────────────────")
    print("  ROJO (R): conecta fila 0 ↔ fila N-1  (Norte-Sur)")
    print("  AZUL (B): conecta col 0 ↔ col N-1   (Oeste-Este)")
    print("  Movimiento: ingresa 'fila columna'  (ej: 3 7)")
    print("  Esquinas prohibidas. Cada color solo juega")
    print("  dentro de los bordes opuestos al suyo.")
    print("  ─────────────────────────────────────────────\n")


def play_console():
    """Ejecuta el bucle principal de juego Humano vs IA por consola."""
    print_banner()

    # ── Configuración ──────────────────────────────────────────
    print("Configuración de la partida")
    print("──────────────────────────")
    try:
        n_str = input("  Tamaño del tablero [12]: ").strip() or "12"
        n     = int(n_str)
        n     = max(6, min(n, 24))
    except ValueError:
        n = 12

    print(f"\n  ¿Qué color quieres jugar?")
    print("  1 → ROJO (conecta Norte-Sur)")
    print("  2 → AZUL (conecta Oeste-Este)")
    human_choice = input("  Elección [1]: ").strip() or "1"
    human_color  = RED if human_choice != "2" else BLU
    ai_color     = BLU if human_color == RED else RED

    try:
        depth_str = input("  Profundidad de la IA (1-5) [3]: ").strip() or "3"
        depth     = int(depth_str)
        depth     = max(1, min(depth, 5))
    except ValueError:
        depth = 3

    game = TwixtGame(n)
    ai   = MinimaxAI(color=ai_color, max_depth=depth,
                     beam_width=15, time_limit=8.0)

    print_rules(n)
    print(f"  Tú juegas con {COLOR_NAME[human_color]} | "
          f"IA juega con {COLOR_NAME[ai_color]}\n")

    game.display()

    # ── Bucle principal ────────────────────────────────────────
    while not game.is_terminal():
        current = game.turn
        print(f"  Turno de: {COLOR_NAME[current]}", end="")

        if current == human_color:
            print("  (TÚ)")
            while True:
                raw = input("  Movimiento (fila col): ").strip()
                if raw.lower() in ('q', 'quit', 'salir'):
                    print("  ¡Hasta luego!")
                    return
                pos = parse_input(raw, n)
                if pos is None:
                    print("  ✗ Formato incorrecto. Usa: fila columna")
                    continue
                r, c = pos
                if not game.is_legal(r, c):
                    print(f"  ✗ Movimiento ilegal ({r},{c}). Intenta de nuevo.")
                    continue
                game.make_move(r, c)
                break
        else:
            print("  (IA pensando...)")
            move = ai.choose_move(game)
            if move is None:
                print("  IA no tiene movimientos disponibles.")
                break
            r, c = move
            print(f"  IA juega en: ({r}, {c})")
            game.make_move(r, c)

        game.display()

        if game.winner:
            break

    # ── Resultado ──────────────────────────────────────────────
    print("\n" + "═" * 52)
    if game.winner == human_color:
        print("  🏆  ¡GANASTE! ¡Felicidades!")
    elif game.winner == ai_color:
        print("  🤖  La IA ha ganado esta vez. ¡Sigue intentando!")
    elif game.winner:
        print(f"  {COLOR_NAME[game.winner]} gana.")
    else:
        print("  Empate (sin movimientos legales).")
    print("═" * 52 + "\n")


def demo_ai_vs_ai(n: int = 8, depth: int = 2):
    """
    Partida rápida IA vs IA para demostración.

    Parámetros:
        n: tamaño del tablero.
        depth: profundidad de búsqueda de ambas IAs.
    """
    print_banner()
    print(f"  DEMO: IA (ROJO) vs IA (AZUL) | Tablero {n}×{n} | Profundidad {depth}\n")
    game  = TwixtGame(n)
    ai_r  = MinimaxAI(RED, max_depth=depth, beam_width=10, time_limit=5.0)
    ai_b  = MinimaxAI(BLU, max_depth=depth, beam_width=10, time_limit=5.0)

    move_count = 0
    while not game.is_terminal() and move_count < n * n:
        ai = ai_r if game.turn == RED else ai_b
        move = ai.choose_move(game)
        if move is None:
            break
        r, c = move
        color_name = COLOR_NAME[game.turn]
        game.make_move(r, c)
        move_count += 1
        print(f"  Turno {move_count:2d}: {color_name} → ({r},{c})")

        if game.winner:
            break

    game.display()
    if game.winner:
        print(f"\n  ✓ GANADOR: {COLOR_NAME[game.winner]}\n")
    else:
        print("\n  Partida sin ganador (tablero lleno o sin movimientos).\n")
