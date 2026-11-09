"""Score scale shared by heuristics and search (OPEN_QUESTIONS Q4)."""
WIN_SCORE = 1_000_000.0       # search: win = WIN_SCORE + depth_left, loss = negative
HEURISTIC_LIMIT = 100_000.0   # heuristics must stay within +/- this value
