"""jetcorsair: part 1's jetpacker model in the colours of part 2 (models/_derive.py) -- jet corsair (episode 4 gunship, box 26 x 36)."""
from models._derive import derive

globals().update(derive('jetpacker', 'jetcorsair', {'violet': 'crimson', 'purple': 'purple', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'brown', 'steel': 'tan', 'blue': 'red'}))
