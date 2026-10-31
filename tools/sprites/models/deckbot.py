"""deckbot: part 1's trooper model in the colours of part 2 (models/_derive.py) -- pirate deck automaton (episode 4 walker, box 24 x 42)."""
from models._derive import derive

globals().update(derive('trooper', 'deckbot', {'violet': 'crimson', 'purple': 'purple', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'brown', 'steel': 'tan', 'blue': 'red'}))
