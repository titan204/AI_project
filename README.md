# Cubic Player — Project 01 (architectural skeleton)

Intelligent player for Cubic (4x4x4 3D Tic-Tac-Toe) using Minimax, Alpha-Beta Pruning and
heuristic functions. **This repository currently contains structure only — no functionality.**

- Architecture, layers, contracts: [ARCHITECTURE.md](ARCHITECTURE.md)
- Undecided items for the team: [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md)

Layout:

```
src/cubic/{domain,engine,game,ui,app}/     (ui/tk = Tkinter implementation)
tests/{domain,engine,game,ui}/
```

Conventions: snake_case modules, one contract per module, constructor injection, no layer imports
to the right of itself, no abstract classes (plain classes, duck typing); every unimplemented body raises `NotImplementedError("<what>: not implemented (team task)")`.

Run (will raise NotImplementedError until wiring is done): `PYTHONPATH=src python -m cubic`
