# Cubic Player - Architecture

No abstract classes: every class is concrete and each member implements the method bodies
(`NotImplementedError` = still to do). Collaborators are passed in the constructor
(heuristics, orderers, agents are duck-typed: they only need the one method named below).

```
domain  <-  engine  <-  game  <-  ui        app = composition root (imports everything)
```
A layer imports only layers to its left.

| File | Class | Member |
|---|---|---|
| domain/board.py | Board | M1 |
| domain/rules.py | RulesEngine | M1 |
| engine/heuristics/{open_lines,positional,composite}.py | OpenLinesHeuristic, PositionalHeuristic, WeightedSumHeuristic (`evaluate`) | M2 |
| engine/search/move_ordering.py | CenterFirstOrderer, HeuristicOrderer (`order`) | M2 |
| engine/search/{common,minimax,alpha_beta}.py | MinimaxSearch, AlphaBetaSearch (`find_best_move`) | M3 |
| game/{agents,controller}.py, app/composition.py | HumanAgent, AIAgent, GameController, run() | M4 |
| ui/tk/{layout,theme,board_widget}.py | BoardWidget | M5 |
| ui/tk/{view,decision_panel}.py | TkGameView, DecisionPanel | M6 |
