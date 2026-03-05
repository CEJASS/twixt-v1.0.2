# FOLDER_STRUCTURE.md

```
proyecto twixt v1.0.2/
├── twixt/                 # Paquete principal del motor de juego
│   ├── __init__.py        # Re-exporta clases y constantes públicas
│   ├── constants.py       # Constantes del juego (EMPTY, RED, BLU, etc.)
│   ├── geometry.py        # Funciones de cruce de segmentos
│   ├── game.py            # Clase TwixtGame (tablero, puentes, BFS)
│   ├── heuristic.py       # Función evaluate() y utilidades de BFS
│   ├── ai.py              # Clase MinimaxAI (Alfa-Beta + Beam Search)
│   └── console.py         # Interfaz de consola (Humano vs IA, demo)
├── .agent/                # Metadatos del agente
│   └── docs/
│       └── FOLDER_STRUCTURE.md  # Este archivo
├── DOCS/                  # Documentación del proyecto
│   └── DEVELOPER_GUIDE.md # Guía para desarrolladores
├── twixt_game.py          # Punto de entrada principal
├── twixt_tests.py         # Tests unitarios (22 tests)
├── README.md              # Documentación general del proyecto
├── PROJECT_INFO.md        # Historial de cambios del proyecto
└── DEBUG_REPORT.md        # Registro de debugging y resolución
```
