"""Theme `crown`: The flagship's throne halls: velvet purple and gold (citadel's painters); pools of stolen liquid starlight."""
from reskin import derive

globals().update(derive('citadel', {'VI': 'purple', 'PU': 'crimson', 'MG': 'yellow', 'CY': 'yellow', 'TE': 'orange'}, liquid=('yellow', 'ice', True, 61)))
