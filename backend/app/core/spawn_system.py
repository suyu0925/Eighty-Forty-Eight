import random
import hashlib
import json
from typing import List, Tuple
from app.models import Grid, Tile, GameState

class SpawnSystem:
    def __init__(self, size: int = 8):
        self.size = size

    def get_max_tile_value(self, grid: Grid) -> int:
        max_val = 0
        for row in grid:
            for tile in row:
                if tile and tile.value > max_val:
                    max_val = tile.value
        return max_val

    def get_spawn_pool(self, max_val: int) -> List[int]:
        # Smart spawning: dynamic adjustment based on max number
        if max_val >= 4096:
            return [2, 4, 8]
        elif max_val >= 64:
            return [2, 4]
        else:
            return [2]

    def spawn_tile(self, grid: Grid, ban_list: List[str] = None) -> Tuple[Grid, bool, str]:
        """
        Spawns a new tile on the grid.
        Returns (new_grid, success, fingerprint).
        fingerprint is the signature of the spawned tile (e.g., "r-c-value").
        """
        if ban_list is None:
            ban_list = []

        empty_cells = []
        for r in range(self.size):
            for c in range(self.size):
                if grid[r][c] is None:
                    empty_cells.append((r, c))

        if not empty_cells:
            return grid, False, ""

        max_val = self.get_max_tile_value(grid)
        pool = self.get_spawn_pool(max_val)
        
        # Filter out banned combinations
        candidates = []
        for r, c in empty_cells:
            for val in pool:
                fp = f"{r}-{c}-{val}"
                if fp not in ban_list:
                    candidates.append((r, c, val, fp))
        
        if candidates:
            r, c, value, fingerprint = random.choice(candidates)
        else:
            # Fallback if all valid moves are banned
            r, c = random.choice(empty_cells)
            value = random.choice(pool)
            fingerprint = f"{r}-{c}-{value}"
        
        # Create new tile
        grid[r][c] = Tile.new(value)
        
        return grid, True, fingerprint

    def calculate_grid_hash(self, grid: Grid) -> str:
        """
        Calculates a hash of the grid state (values only) to prevent loops.
        """
        simple_grid = [[t.value if t else 0 for t in row] for row in grid]
        grid_str = json.dumps(simple_grid)
        return hashlib.sha256(grid_str.encode()).hexdigest()

    def check_duplicate(self, grid: Grid, history_hashes: List[str]) -> bool:
        """
        Checks if the current grid state exists in history (duplicate prevention).
        """
        current_hash = self.calculate_grid_hash(grid)
        return current_hash in history_hashes
