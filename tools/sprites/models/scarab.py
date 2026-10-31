"""scarab: part 1's crystalcrab model in the colours of part 2 (models/_derive.py) -- golden scarab (episode 3 walker, box 30 x 20)."""
from models._derive import derive

globals().update(derive('crystalcrab', 'scarab', {'ice': 'tan', 'cyan': 'yellow', 'blue': 'orange', 'violet': 'orange', 'purple': 'brown', 'slate': 'brown', 'steel': 'tan', 'teal': 'olive', 'magenta': 'red'}))
