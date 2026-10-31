"""Theme `vault`: The founders' vaults under Kharra: sandstone with gold veins and crystals (crystal's painters); molten gold."""
from reskin import derive

globals().update(derive('crystal', {'VI': 'tan', 'PU': 'brown', 'MG': 'yellow', 'CY': 'orange', 'BL': 'brown', 'TE': 'olive'}, liquid=('orange', 'yellow', True, 53)))
