from typing import Tuple
from app.models import Grid, Tile, Direction, GameState
from app.core.spawn_system import SpawnSystem

class GameEngine:
    def __init__(self, size: int = 8):
        self.size = size
        self.spawn_system = SpawnSystem(size)

    def init_game(self) -> GameState:
        grid = [[None for _ in range(self.size)] for _ in range(self.size)]
        # Initial spawn (usually 2 tiles)
        grid, _, fp1 = self.spawn_system.spawn_tile(grid)
        grid, _, fp2 = self.spawn_system.spawn_tile(grid, ban_list=[fp1] if fp1 else [])
        
        banned = []
        if fp1: banned.append(fp1)
        if fp2: banned.append(fp2)
        
        return GameState(
            grid=grid,
            score=0,
            game_over=False,
            won=False,
            step_count=0,
            history_hashes=[self.spawn_system.calculate_grid_hash(grid)],
            banned_fingerprints=banned
        )

    def move(self, state: GameState, direction: Direction) -> Tuple[GameState, bool]:
        """
        Executes a move. Returns (new_state, changed).
        """
        if state.game_over:
            return state, False

        grid = [row[:] for row in state.grid] # Shallow copy of rows
        # Deep copy is needed for rows if we modify them, but we replace tiles or None. 
        # Actually list of lists needs deeper copy if we modify lists inside.
        grid = [row[:] for row in state.grid] 
        
        score_delta = 0
        moved = False
        
        # Reset merged_from for all tiles before move
        for r in range(self.size):
            for c in range(self.size):
                if grid[r][c]:
                    grid[r][c].merged_from = None

        if direction == Direction.UP:
            grid, score_delta, moved = self._move_vertical(grid, -1)
        elif direction == Direction.DOWN:
            grid, score_delta, moved = self._move_vertical(grid, 1)
        elif direction == Direction.LEFT:
            grid, score_delta, moved = self._move_horizontal(grid, -1)
        elif direction == Direction.RIGHT:
            grid, score_delta, moved = self._move_horizontal(grid, 1)

        if moved:
            # Spawn new tile
            grid, spawned, fingerprint = self.spawn_system.spawn_tile(grid, ban_list=state.banned_fingerprints)
            if not spawned:
                # Could be game over if full, but let's check moves availability later
                pass
            
            # Check game over / win
            game_over = not self._can_move(grid)
            won = state.won or any(tile.value >= 2048 for row in grid for tile in row if tile)
            
            # Update history hash
            current_hash = self.spawn_system.calculate_grid_hash(grid)
            new_hashes = state.history_hashes + [current_hash]
            
            new_banned = state.banned_fingerprints[:]
            if fingerprint:
                new_banned.append(fingerprint)
            
            new_state = GameState(
                grid=grid,
                score=state.score + score_delta,
                game_over=game_over,
                won=won,
                step_count=state.step_count + 1,
                history_hashes=new_hashes,
                banned_fingerprints=new_banned
            )
            return new_state, True
        
        return state, False

    def _move_horizontal(self, grid: Grid, step: int) -> Tuple[Grid, int, bool]:
        moved = False
        score = 0
        
        r_range = range(self.size)
        c_range = range(self.size) if step < 0 else range(self.size - 1, -1, -1)
        
        for r in r_range:
            # Extract non-null tiles
            row_tiles = []
            for c in c_range:
                if grid[r][c]:
                    row_tiles.append(grid[r][c])
            
            # Merge logic
            new_row_tiles = []
            skip = False
            for i in range(len(row_tiles)):
                if skip:
                    skip = False
                    continue
                
                current = row_tiles[i]
                if i + 1 < len(row_tiles) and row_tiles[i+1].value == current.value:
                    # Merge
                    next_tile = row_tiles[i+1]
                    new_val = current.value * 2
                    merged_tile = Tile.new(new_val)
                    merged_tile.merged_from = [current.id, next_tile.id]
                    new_row_tiles.append(merged_tile)
                    score += new_val
                    skip = True
                    moved = True # Merge counts as move? Yes usually.
                else:
                    new_row_tiles.append(current)
            
            # Pad with None
            final_row = [None] * self.size
            if step < 0: # Left
                for i, tile in enumerate(new_row_tiles):
                    final_row[i] = tile
            else: # Right
                for i, tile in enumerate(new_row_tiles):
                    final_row[self.size - 1 - i] = tile
            
            # Check if row changed
            for c in range(self.size):
                if (grid[r][c] is None and final_row[c] is not None) or \
                   (grid[r][c] is not None and final_row[c] is None) or \
                   (grid[r][c] and final_row[c] and grid[r][c].id != final_row[c].id):
                    moved = True
            
            grid[r] = final_row
            
        return grid, score, moved

    def _move_vertical(self, grid: Grid, step: int) -> Tuple[Grid, int, bool]:
        # Transpose, move horizontal, transpose back
        transposed = [[grid[r][c] for r in range(self.size)] for c in range(self.size)]
        
        new_transposed, score, moved = self._move_horizontal(transposed, step)
        
        new_grid = [[new_transposed[c][r] for c in range(self.size)] for r in range(self.size)]
        
        # We need to copy new_grid back to grid reference if we want to mutate, 
        # or just return new_grid. The caller expects grid.
        return new_grid, score, moved

    def _can_move(self, grid: Grid) -> bool:
        # Check for empty cells
        for r in range(self.size):
            for c in range(self.size):
                if grid[r][c] is None:
                    return True
        
        # Check for merges
        for r in range(self.size):
            for c in range(self.size):
                val = grid[r][c].value
                # Check right
                if c + 1 < self.size and grid[r][c+1] and grid[r][c+1].value == val:
                    return True
                # Check down
                if r + 1 < self.size and grid[r+1][c] and grid[r+1][c].value == val:
                    return True
        return False
