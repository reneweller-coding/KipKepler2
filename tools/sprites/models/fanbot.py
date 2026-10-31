"""fanbot: part 1's turret model in the colours of part 2 (models/_derive.py) -- fan turret blowing gusts (episode 1 guster, box 26 x 26)."""
from models._derive import derive

globals().update(derive('turret', 'fanbot', {'steel': 'tan', 'slate': 'brown', 'red': 'cyan', 'crimson': 'teal', 'teal': 'cyan', 'grey': 'tan', 'orange': 'ice'}))
