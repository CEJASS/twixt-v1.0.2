"""
Tests unitarios para el motor de Twixt.
Ejecutar: python twixt_tests.py
"""

import sys
sys.path.insert(0, '.')
from twixt import TwixtGame, MinimaxAI, evaluate, RED, BLU, EMPTY

PASS = "✓"
FAIL = "✗"
results = []

def test(name, condition):
    status = PASS if condition else FAIL
    results.append((status, name))
    print(f"  {status}  {name}")

print("\n══════════════════════════════════════════")
print("  TESTS – Motor Twixt")
print("══════════════════════════════════════════\n")

# ── 1. Tablero y movimientos legales ──────────────────────────
print("1. Tablero y movimientos legales")
g = TwixtGame(6)

test("Celda central vacía",            g.board[3][3] == EMPTY)
test("Esquina (0,0) ilegal",           not g.is_legal(0, 0))
test("Esquina (5,5) ilegal",           not g.is_legal(5, 5, RED))
test("Borde fila 0 ilegal para RED",   not g.is_legal(0, 2, RED))
test("Borde col 0 ilegal para BLU",    not g.is_legal(2, 0, BLU))
test("(2,2) legal para RED",           g.is_legal(2, 2, RED))
test("(2,2) legal para BLU",           g.is_legal(2, 2, BLU))
print()

# ── 2. Colocación de clavijas ─────────────────────────────────
print("2. Colocación de clavijas")
g = TwixtGame(8)
ok = g.make_move(1, 1)
test("Movimiento legal se ejecuta",    ok)
test("Celda marcada con RED",          g.board[1][1] == RED)
test("Turno pasa a BLU",              g.turn == BLU)

ok2 = g.make_move(1, 1)   # celda ya ocupada
test("Movimiento ilegal rechazado",    not ok2)
print()

# ── 3. Formación de puentes ───────────────────────────────────
print("3. Formación de puentes")
g = TwixtGame(10)
g.make_move(1, 1)  # RED
g.make_move(2, 4)  # BLU
g.make_move(3, 2)  # RED ← salto de caballo desde (1,1): dr=2,dc=1

test("Puente RED formado entre (1,1)-(3,2)",
     len(g.bridges[RED]) == 1)
test("(1,1) y (3,2) en grafo RED",
     (1,1) in g.graph[RED] and (3,2) in g.graph[RED])
test("Sin puentes BLU (solo una clavija)",
     len(g.bridges[BLU]) == 0)
print()

# ── 4. Deshacer movimiento ────────────────────────────────────
print("4. Undo")
g = TwixtGame(10)
g.make_move(1, 1)  # RED
g.make_move(2, 4)  # BLU
g.make_move(3, 2)  # RED (forma puente)
g.undo_move()       # quitar (3,2)

test("Celda (3,2) vacía tras undo",    g.board[3][2] == EMPTY)
test("Turno vuelve a RED",             g.turn == RED)
test("Puente RED eliminado",           len(g.bridges[RED]) == 0)
print()

# ── 5. Detección de victoria ──────────────────────────────────
print("5. Detección de victoria (BFS)")

# Construir camino RED: fila 0 → fila 5 en tablero 6×6
#   (0,1)→(2,2)→(4,3) no llega a fila 5; ampliamos
g = TwixtGame(8)
# Ruta RED: (0,2)-(2,3)-(4,2)-(6,3) → pero fila 6 < n-1=7
# Usamos: (0,2)-(2,1)-(4,2)-(6,1) y luego necesitamos llegar a fila 7
# Haremos trampa directa para el test:
g.board[0][2] = RED
g.graph[RED][(0,2)] = []
g.board[2][3] = RED
g.graph[RED][(2,3)] = []
g.board[4][2] = RED
g.graph[RED][(4,2)] = []
g.board[6][3] = RED
g.graph[RED][(6,3)] = []
g.board[7][2] = RED     # fila n-1
g.graph[RED][(7,2)] = []

# Conectar con puentes manuales
for a, b in [((0,2),(2,3)),((2,3),(4,2)),((4,2),(6,3)),((6,3),(7,2))]:
    # (6,3)→(7,2): dr=1,dc=-1 no es salto de caballo, pero manipulamos grafo
    g.graph[RED][a].append(b)
    g.graph[RED][b].append(a)

test("RED con camino 0→7 detecta victoria",
     g._check_win(RED))
test("BLU sin camino no gana",
     not g._check_win(BLU))
print()

# ── 6. Heurística ─────────────────────────────────────────────
print("6. Función heurística")
g = TwixtGame(8)
score_empty = evaluate(g, RED)
test("Tablero vacío → score 0.0",      score_empty == 0.0)

g.make_move(1, 1)  # RED avanza
g.make_move(3, 5)  # BLU avanza
score_after = evaluate(g, RED)
test("Score varía tras movimientos",   score_after != 0.0)
print()

# ── 7. IA elige un movimiento ─────────────────────────────────
print("7. MinimaxAI elige movimiento")
g   = TwixtGame(8)
ai  = MinimaxAI(RED, max_depth=2, beam_width=8, time_limit=3.0)
mv  = ai.choose_move(g)
test("IA devuelve un movimiento válido",
     mv is not None and g.is_legal(*mv, RED))
print()

# ── Resumen ───────────────────────────────────────────────────
total   = len(results)
passed  = sum(1 for s,_ in results if s == PASS)
failed  = total - passed
print("══════════════════════════════════════════")
print(f"  TOTAL: {total}  |  ✓ {passed}  |  ✗ {failed}")
print("══════════════════════════════════════════\n")

if failed:
    sys.exit(1)
