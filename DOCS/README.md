# ♟ Twixt – Agente Inteligente en Python

Motor de juego completo para **Twixt** con IA basada en **Minimax + Poda Alfa-Beta**, interfaz por consola y suite de tests.

---

## Estructura del proyecto

```
proyecto twixt v1.0.2/
├── twixt/                    # Paquete principal
│   ├── __init__.py           # Re-exporta las clases y constantes públicas
│   ├── constants.py          # Constantes: EMPTY, RED, BLU, KNIGHT_MOVES, etc.
│   ├── geometry.py           # Cruce de segmentos (detección de puentes bloqueados)
│   ├── game.py               # Clase TwixtGame (tablero, puentes, victoria)
│   ├── heuristic.py          # Función evaluate() + BFS de progreso
│   ├── ai.py                 # Clase MinimaxAI (Alfa-Beta + Beam Search)
│   └── console.py            # Interfaz de consola: Humano vs IA, demo IA vs IA
├── twixt_game.py             # Punto de entrada (delega al paquete twixt/)
├── twixt_tests.py            # 22 tests unitarios
└── README.md
```

---

## Cómo jugar

```bash
# Partida Humano vs IA (configurable por consola)
python twixt_game.py

# Demo automática IA vs IA
python twixt_game.py demo 8 2
#                         ^n  ^profundidad

# Tests
python twixt_tests.py
```

---

## Reglas implementadas

- Tablero N×N (por defecto 12×12, soporta hasta 24×24)
- **RED** conecta fila 0 ↔ fila N-1 (Norte-Sur)
- **BLU** conecta col 0 ↔ col N-1 (Oeste-Este)
- Las 4 esquinas son neutrales (no se puede jugar ahí)
- Los puentes se forman automáticamente entre clavijas propias a distancia de **salto de caballo** (±1,±2) o (±2,±1)
- Un puente enemigo **bloquea** la formación del propio (se detecta con intersección geométrica de segmentos)

---

## Arquitectura del código

### `twixt/constants.py`
- `EMPTY`, `RED`, `BLU` – valores de celda
- `KNIGHT_MOVES` – los 8 saltos de caballo posibles
- `COLOR_NAME`, `COLOR_CHAR`, `COLOR_GOAL` – diccionarios de representación

### `twixt/game.py` → `TwixtGame`
- `board`: matriz N×N con valores `EMPTY/RED/BLU`
- `bridges`: `dict{color: set(frozenset)}` – puentes activos
- `graph`: `dict{color: dict{pos: [vecinos]}}` – grafo de conexiones
- `make_move / undo_move`: aplicar/deshacer movimientos con historial
- `_check_win`: **BFS** sobre el grafo de puentes para detectar victoria

### `twixt/heuristic.py` → `evaluate(game, color)`
Cuatro componentes ponderados:

| Componente | Peso | Descripción |
|---|---|---|
| Victoria/derrota | ±∞ | Condición terminal |
| Progreso BFS | ×10 | Avance máximo hacia el borde opuesto (normalizado) |
| Puentes formados | ×2 | Cantidad de puentes activos propios vs enemigos |
| Clavijas colocadas | ×0.5 | Masa de presencia en el tablero |
| Componente mayor | ×1.5 | Tamaño del clúster conectado más grande |

### `twixt/ai.py` → `MinimaxAI`
- **Iterative Deepening**: profundiza gradualmente respetando el límite de tiempo
- **Alfa-Beta**: elimina ramas imposibles (ver sección abajo)
- **Beam Search**: solo evalúa los `beam_width` mejores candidatos por capa
- **Move Ordering**: prioriza movimientos cercanos a clavijas propias para mejorar la poda

### `twixt/geometry.py`
- `cross2d()` – producto cruzado 2D
- `segments_cross()` – detección de intersección de segmentos

### `twixt/console.py`
- `play_console()` – bucle Humano vs IA
- `demo_ai_vs_ai()` – partida automática IA vs IA

---

## ¿Por qué la Poda Alfa-Beta mejora el rendimiento?

En Twixt con tablero 12×12 hay aproximadamente **100+ movimientos legales** por turno al inicio de la partida. Sin poda, Minimax a profundidad `d` debe evaluar O(b^d) nodos:

```
d=3 → 100³ = 1,000,000 nodos
d=4 → 100⁴ = 100,000,000 nodos  ← inviable
```

La poda Alfa-Beta elimina ramas que **no pueden cambiar la decisión**:

- **Poda β** (beta cutoff): el maximizador ya encontró un valor `v ≥ β`, por lo que el minimizador nunca elegiría esta rama → se abandona.
- **Poda α** (alpha cutoff): el minimizador encontró `v ≤ α`, garantía del maximizador → se abandona.

Con buen ordenamiento de movimientos (los más prometedores primero), la poda reduce el árbol a O(b^(d/2)):

```
d=4 con poda efectiva → ≈ 100² = 10,000 nodos  ← viable en <1s
```

En Twixt esto es especialmente útil porque el **move ordering por progreso** (movimientos que avanzan hacia el borde contrario primero) genera cortes β muy frecuentes: el agente siempre ve primero los movimientos que elevan su heurística, saturando α rápidamente.

---

## Optimizaciones adicionales

- **Beam Search** (`beam_width=15`): en lugar de explorar todos los movimientos legales, solo considera los 15 más prometedores según la heurística de orden. Reduce b de ~100 a 15.
- **Iterative Deepening**: permite respetar un límite de tiempo devolviendo el mejor movimiento encontrado hasta el momento.
- **Grafo de adyacencia**: la condición de victoria se verifica con BFS en O(V+E) sobre el grafo de puentes, no recorriendo todo el tablero.
- **Clone eficiente**: `TwixtGame.clone()` copia solo las estructuras necesarias para la búsqueda, sin historial ni metadatos extra.

---

## Consejos de rendimiento

| Tablero | Profundidad recomendada | Beam Width | Tiempo aprox/turno |
|---|---|---|---|
| 8×8 | 3–4 | 12 | < 2s |
| 12×12 | 2–3 | 15 | < 5s |
| 24×24 | 2 | 10 | < 8s |

Para tableros de 24×24 se recomienda reducir `beam_width` a 8–10 y limitar `time_limit` a 5–10 segundos.
