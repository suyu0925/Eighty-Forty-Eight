from typing import List, Tuple, Optional
from app.models import GameState

class UndoSystem:
    def __init__(self):
        pass

    def push_state(self, history: List[str], current_state: GameState) -> List[str]:
        """
        Push current state to history stack.
        History stores JSON serialized GameStates to save space/transfer.
        """
        # We store the state BEFORE the move
        # Limit history size if needed, but requirement is 1/3/5 steps, so maybe keep last 10-20.
        # Let's keep last 50 to be safe.
        new_history = history + [current_state.model_dump_json()]
        if len(new_history) > 50:
            new_history = new_history[-50:]
        return new_history

    def undo(self, current_state: GameState, history: List[str], steps: int) -> Tuple[GameState, List[str], bool]:
        """
        Undo N steps.
        Returns (new_state, new_history, success)
        """
        if len(history) < steps:
            return current_state, history, False
        
        # Pop N times
        target_state_json = history[-(steps)]
        new_history = history[:-(steps)]
        
        # Deserialize
        new_state = GameState.model_validate_json(target_state_json)
        
        # Reset duplicate prevention list? 
        # User requirement: "Undo: clear or reset forbidden list"
        # Since we reverted to a previous state, the `history_hashes` inside that state 
        # are also reverted (if they are part of GameState). 
        # My GameState includes `history_hashes`, so reverting the state automatically reverts the hash list.
        # So we just need to return the restored state.
        
        return new_state, new_history, True
