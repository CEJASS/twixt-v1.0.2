# DEVELOPER_GUIDE.md – Twixt

**Última actualización**: 2026-03-05 01:44:00 -04:00

## Estructura modular

El proyecto usa un paquete Python `twixt/` con los siguientes módulos:

| Módulo | Responsabilidad |
|---|---|
| `constants.py` | Valores de celda, movimientos de caballo, diccionarios de display |
| `geometry.py` | Detección de cruce de segmentos para bloqueo de puentes |
| `game.py` | Estado del tablero, puentes, grafo, victoria (BFS) |
| `heuristic.py` | Evaluación heurística multi-componente |
| `ai.py` | Minimax + Alfa-Beta + Beam Search + Iterative Deepening |
| `console.py` | Interfaz de consola para Humano vs IA y demo IA vs IA |
| `__init__.py` | Re-exporta todas las APIs públicas |

## Importaciones

```python
# Desde el paquete (recomendado)
from twixt import TwixtGame, MinimaxAI, evaluate, RED, BLU

# Desde submódulos específicos
from twixt.game import TwixtGame
from twixt.ai import MinimaxAI

# Compatibilidad (funciona igual que antes)
from twixt_game import TwixtGame, MinimaxAI
```

## Ejecución

```bash
py twixt_game.py          # Humano vs IA
py twixt_game.py demo 8 2 # Demo IA vs IA
py twixt_tests.py         # Tests (22 tests)
```

## Historial
| Fecha | Cambio |
|---|---|
| 2026-03-05 01:44 | Modularización completa del proyecto |
