"""Theme `sunken`: The drowned city below Pelagia: blue-green carved stone (citadel's painters); algae makes `%` slippery; black brine."""
from reskin import derive

globals().update(derive('citadel', {'VI': 'teal', 'PU': 'blue', 'MG': 'cyan', 'CR': 'teal', 'SL': 'slate'}, liquid=('blue', 'cyan', True, 43)))
