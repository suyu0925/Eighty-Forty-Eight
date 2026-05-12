import json
import uuid
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from redis.asyncio import Redis
from app.models import (
    GameState, GameResponse, MoveRequest, UndoRequest, CreateGameRequest,
    Direction
)
from app.core.game_engine import GameEngine
from app.core.undo_system import UndoSystem

router = APIRouter()
game_engine = GameEngine()
undo_system = UndoSystem()

# Redis dependency will be injected from main app or global
# For now, we assume a global redis instance or create one.
# Better to use dependency injection.

async def get_redis():
    # We will initialize this in main.py and store it in app.state
    # But for cleaner dependency, let's create a new pool or use a singleton.
    # We'll rely on the app state being passed or a global variable set in main.
    from app.main import redis_client
    return redis_client

@router.post("/start", response_model=GameResponse)
async def start_game(request: CreateGameRequest, redis: Redis = Depends(get_redis)):
    room_id = request.room_id or str(uuid.uuid4())
    
    # Check if game exists
    existing_data = await redis.get(f"game:{room_id}:state")
    if existing_data:
        state = GameState.model_validate_json(existing_data)
    else:
        state = game_engine.init_game()
        # Initialize history
        await redis.set(f"game:{room_id}:history", json.dumps([]))
    
    # Save state
    await redis.set(f"game:{room_id}:state", state.model_dump_json())
    
    # Check history for undo availability
    history_json = await redis.get(f"game:{room_id}:history")
    history = json.loads(history_json) if history_json else []
    
    return GameResponse(
        room_id=room_id,
        grid=state.grid,
        score=state.score,
        game_over=state.game_over,
        won=state.won,
        can_undo=len(history) > 0
    )

@router.get("/state/{room_id}", response_model=GameResponse)
async def get_state(room_id: str, redis: Redis = Depends(get_redis)):
    data = await redis.get(f"game:{room_id}:state")
    if not data:
        raise HTTPException(status_code=404, detail="Game not found")
    
    state = GameState.model_validate_json(data)
    history_json = await redis.get(f"game:{room_id}:history")
    history = json.loads(history_json) if history_json else []
    
    return GameResponse(
        room_id=room_id,
        grid=state.grid,
        score=state.score,
        game_over=state.game_over,
        won=state.won,
        can_undo=len(history) > 0
    )

@router.post("/move/{room_id}", response_model=GameResponse)
async def move(room_id: str, request: MoveRequest, redis: Redis = Depends(get_redis)):
    data = await redis.get(f"game:{room_id}:state")
    if not data:
        raise HTTPException(status_code=404, detail="Game not found")
    
    current_state = GameState.model_validate_json(data)
    
    # Save to history before move
    history_json = await redis.get(f"game:{room_id}:history")
    history = json.loads(history_json) if history_json else []
    
    # Try move
    new_state, changed = game_engine.move(current_state, request.direction)
    
    if changed:
        # Push old state to history
        new_history = undo_system.push_state(history, current_state)
        
        # Save new state and history
        await redis.set(f"game:{room_id}:state", new_state.model_dump_json())
        await redis.set(f"game:{room_id}:history", json.dumps(new_history))
        
        current_state = new_state
        history = new_history
    
    return GameResponse(
        room_id=room_id,
        grid=current_state.grid,
        score=current_state.score,
        game_over=current_state.game_over,
        won=current_state.won,
        can_undo=len(history) > 0
    )

@router.post("/undo/{room_id}", response_model=GameResponse)
async def undo(room_id: str, request: UndoRequest, redis: Redis = Depends(get_redis)):
    data = await redis.get(f"game:{room_id}:state")
    if not data:
        raise HTTPException(status_code=404, detail="Game not found")
    
    current_state = GameState.model_validate_json(data)
    
    history_json = await redis.get(f"game:{room_id}:history")
    history = json.loads(history_json) if history_json else []
    
    new_state, new_history, success = undo_system.undo(current_state, history, request.steps)
    
    if success:
        await redis.set(f"game:{room_id}:state", new_state.model_dump_json())
        await redis.set(f"game:{room_id}:history", json.dumps(new_history))
        current_state = new_state
        history = new_history
    
    return GameResponse(
        room_id=room_id,
        grid=current_state.grid,
        score=current_state.score,
        game_over=current_state.game_over,
        won=current_state.won,
        can_undo=len(history) > 0,
        message="Undo successful" if success else "Cannot undo that many steps"
    )

@router.post("/reset/{room_id}", response_model=GameResponse)
async def reset_game(room_id: str, redis: Redis = Depends(get_redis)):
    # Initialize new game state
    state = game_engine.init_game()
    
    # Reset history
    await redis.set(f"game:{room_id}:history", json.dumps([]))
    
    # Save new state
    await redis.set(f"game:{room_id}:state", state.model_dump_json())
    
    return GameResponse(
        room_id=room_id,
        grid=state.grid,
        score=state.score,
        game_over=state.game_over,
        won=state.won,
        can_undo=False,
        message="Game reset successful"
    )