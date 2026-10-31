"""shellcrab: part 1's beetle model in the colours of part 2 (models/_derive.py) -- armoured reef crab (episode 2 walker, front shell, box 30 x 22)."""
from models._derive import derive

globals().update(derive('beetle', 'shellcrab', {'green': 'orange', 'lime': 'yellow', 'olive': 'red', 'teal': 'rose', 'brown': 'crimson', 'purple': 'red', 'violet': 'rose', 'cyan': 'ice'}))
