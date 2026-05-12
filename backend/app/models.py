from typing import List, Optional, Union
from pydantic import BaseModel
from enum import Enum
import uuid

class Direction(str, Enum):
    UP = "UP"
    DOWN = "DOWN"
    LEFT = "LEFT"
    RIGHT = "RIGHT"

class Tile(BaseModel):
    value: int
    id: str  # Unique ID for frontend animation key
    merged_from: Optional[List[str]] = None # IDs of tiles that merged into this one

    @staticmethod
    def new(value: int = 2) -> 'Tile':
        return Tile(value=value, id=str(uuid.uuid4()))

# Grid is 8x8, can contain Tile or None (0)
Grid = List[List[Optional[Tile]]]

class GameState(BaseModel):
    grid: Grid
    score: int
    game_over: bool
    won: bool
    step_count: int
    history_hashes: List[str] = [] # For duplicate prevention
    banned_fingerprints: List[str] = [] # For spawn fingerprinting

class GameResponse(BaseModel):
    room_id: str
    grid: Grid
    score: int
    game_over: bool
    won: bool
    can_undo: bool
    message: Optional[str] = None

class MoveRequest(BaseModel):
    direction: Direction

class UndoRequest(BaseModel):
    steps: int

class CreateGameRequest(BaseModel):
    room_id: Optional[str] = None
