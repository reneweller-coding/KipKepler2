"""Theme `sky`: Nimbus Skyharbor's docks: brass-and-timber decks of a harbour city in the clouds (station's painters, warm ramps); the storm gas pools glow violet."""
from reskin import derive

globals().update(derive('station', {'ST': 'tan', 'SL': 'brown', 'TE': 'cyan', 'OR': 'orange', 'BL': 'blue'}, liquid=('violet', 'magenta', True, 31)))
