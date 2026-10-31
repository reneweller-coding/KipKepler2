"""tombguard: part 1's shieldbot model in the colours of part 2 (models/_derive.py) -- tomb guard with a shield (episode 3 armoured walker, box 30 x 36)."""
from models._derive import derive

globals().update(derive('shieldbot', 'tombguard', {'magenta': 'yellow', 'violet': 'tan', 'purple': 'brown', 'cyan': 'orange', 'slate': 'brown', 'steel': 'tan', 'crimson': 'orange', 'teal': 'olive', 'blue': 'orange'}))
