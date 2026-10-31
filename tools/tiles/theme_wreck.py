"""Theme `wreck`: The Hollow Crown's wrecks: patched rusty plates (hull's painters); coolant leaks glow cyan."""
from reskin import derive

globals().update(derive('hull', {'GY': 'brown', 'ST': 'olive', 'SL': 'slate', 'OR': 'red', 'BL': 'teal'}, liquid=('cyan', 'ice', True, 59)))
