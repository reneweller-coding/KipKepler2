"""cannoneer: part 1's brute model in the colours of part 2 (models/_derive.py) -- cannoneer automaton (episode 4 heavy, box 40 x 50)."""
from models._derive import derive

globals().update(derive('brute', 'cannoneer', {'violet': 'crimson', 'purple': 'purple', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'brown', 'steel': 'tan', 'blue': 'red'}))
