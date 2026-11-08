# Cubic Player — Architecture (Project No. 1, skeleton only)

Source of truth: course brief AI310/CS361 Fall 2026, item 1 ("An Intelligent Cubic Player
using the Minimax Algorithm, Alpha-Beta Pruning, and Heuristic Functions"), implemented in Python.

## Layers and dependency rule

```
domain  <-  engine  <-  game  <-  ui
                              \
                               app   (composition root; imports everything)
```

A layer may import only layers to its left. `domain` imports nothing from the project.
Communication across layers is through the abstract contracts listed below; concrete classes
are wired only in `cubic.app.composition`.

| Layer  | Package        | Responsibility |
|--------|----------------|----------------|
| Domain | `cubic.domain` | Vocabulary (`Coordinate`, `Move`, `PlayerId`, `GameStatus`), `Board` contract, `RulesEngine` contract. |
| Engine | `cubic.engine` | Adversarial search (`MinimaxSearch`, `AlphaBetaSearch`), move ordering, heuristic functions, search statistics. |
| Game   | `cubic.game`   | `GameController` (turn flow), `PlayerAgent` (`HumanAgent`, `AIAgent`). |
| UI     | `cubic.ui`     | `GameView` contract + `cubic.ui.tk` (Tkinter): empty `TkGameView`, `BoardWidget`, `DecisionPanel`. Screens, board rendering, input, AI-decision display are the UI team's. |
| App    | `cubic.app`    | Composition root and entry point (`python -m cubic`). |

## Contracts created

- `domain.board.Board` — `get`, `place`, `remove`, `copy`
- `domain.rules.RulesEngine` — `legal_moves`, `is_legal`, `status`, `winner`, `winning_lines`
- `engine.heuristics.base.HeuristicFunction` — `evaluate(board, perspective)`
- `engine.search.base.SearchAlgorithm` — `find_best_move(board, player, config)`
- `engine.search.move_ordering.MoveOrderer` — `order(board, moves)`
- `game.agents.PlayerAgent` — `choose_move(board, player)`
- `ui.contracts.GameView` — `render_board`, `request_human_move`, `show_ai_decision`, `show_status`

Data types: `SearchConfig`, `SearchResult`, `SearchStatistics`, `Coordinate`, `Move`, enums.

## Independent work packages (suggested split)

1. Board + RulesEngine implementations (`domain`)
2. Heuristic function(s) (`engine/heuristics`)
3. Minimax (`engine/search/minimax.py`)
4. Alpha-Beta + move ordering (`engine/search/alpha_beta.py`, `move_ordering.py`)
5. GameController + agents (`game`)
6. Tkinter UI: `TkGameView`, `BoardWidget`, `DecisionPanel` (`ui/tk`)
7. Wiring (`app/composition.py`) — last

## Intentionally NOT implemented

Every method body raises `NotImplementedError` or is an abstract declaration. No rules,
search, heuristics, UI, sample data or tests exist yet. Nothing here works as a game.
