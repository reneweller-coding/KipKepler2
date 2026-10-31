"""musketeer: part 1's deckguard model in the colours of part 2 (models/_derive.py) -- pirate musketeer automaton (episode 4 shooter, box 24 x 42)."""
from models._derive import derive

globals().update(derive('deckguard', 'musketeer', {'violet': 'crimson', 'purple': 'purple', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'brown', 'steel': 'tan', 'blue': 'red'}))
