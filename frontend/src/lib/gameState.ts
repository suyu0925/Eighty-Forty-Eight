import { create } from 'zustand';
import { GameResponse, gameApi, Direction } from './apiClient';

interface GameState {
  roomId: string | null;
  grid: GameResponse['grid'];
  score: number;
  gameOver: boolean;
  won: boolean;
  canUndo: boolean;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  initGame: (roomId?: string) => Promise<void>;
  resetGame: () => Promise<void>;
  move: (direction: Direction) => Promise<void>;
  undo: (steps: number) => Promise<void>;
  syncState: () => Promise<void>;
}

export const useGameStore = create<GameState>((set, get) => ({
  roomId: null,
  grid: Array(8).fill(Array(8).fill(null)),
  score: 0,
  gameOver: false,
  won: false,
  canUndo: false,
  isLoading: false,
  error: null,

  initGame: async (roomId) => {
    set({ isLoading: true, error: null });
    try {
      // If roomId is provided, try to get state first, if fails (404), start new
      let data: GameResponse;
      if (roomId) {
        try {
          data = await gameApi.getState(roomId);
        } catch (e) {
            // If fetch fails, maybe try to start? 
            // Or if user provided explicit room, we should fail?
            // User requirement: "Frontend load same game via URL param".
            // If room doesn't exist, create it with that ID.
            data = await gameApi.start(roomId);
        }
      } else {
        data = await gameApi.start();
      }
      
      set({
        roomId: data.room_id,
        grid: data.grid,
        score: data.score,
        gameOver: data.game_over,
        won: data.won,
        canUndo: data.can_undo,
        isLoading: false,
      });
      
      // Update URL if room changed
      if (typeof window !== 'undefined' && !roomId) {
        window.history.pushState({}, '', `?room=${data.room_id}`);
      }
      
    } catch (err) {
      set({ error: 'Failed to start game', isLoading: false });
    }
  },

  resetGame: async () => {
    const { roomId, isLoading } = get();
    if (!roomId || isLoading) return;

    set({ isLoading: true, error: null });
    try {
      const data = await gameApi.reset(roomId);
      set({
        grid: data.grid,
        score: data.score,
        gameOver: data.game_over,
        won: data.won,
        canUndo: data.can_undo,
        isLoading: false,
      });
    } catch (err) {
      set({ error: 'Failed to reset game', isLoading: false });
    }
  },

  move: async (direction) => {
    const { roomId, isLoading, gameOver } = get();
    if (!roomId || isLoading || gameOver) return;

    // Optimistic update? Maybe risky with complex merge logic.
    // Let's just wait for server.
    // set({ isLoading: true }); // Don't block UI with loading spinner for moves, just ignore inputs
    
    try {
      const data = await gameApi.move(roomId, direction);
      set({
        grid: data.grid,
        score: data.score,
        gameOver: data.game_over,
        won: data.won,
        canUndo: data.can_undo,
      });
    } catch (err) {
      console.error(err);
    }
  },

  undo: async (steps) => {
    const { roomId, isLoading } = get();
    if (!roomId || isLoading) return;

    set({ isLoading: true });
    try {
      const data = await gameApi.undo(roomId, steps);
      set({
        grid: data.grid,
        score: data.score,
        gameOver: data.game_over,
        won: data.won,
        canUndo: data.can_undo,
        isLoading: false,
      });
    } catch (err) {
      set({ error: 'Failed to undo', isLoading: false });
    }
  },
  
  syncState: async () => {
      const { roomId } = get();
      if (!roomId) return;
      try {
          const data = await gameApi.getState(roomId);
          set({
            grid: data.grid,
            score: data.score,
            gameOver: data.game_over,
            won: data.won,
            canUndo: data.can_undo,
          });
      } catch (e) {
          console.error("Sync failed", e);
      }
  }
}));
