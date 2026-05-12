import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || '/api';

export const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export type Direction = 'UP' | 'DOWN' | 'LEFT' | 'RIGHT';

export interface Tile {
  value: number;
  id: string;
  merged_from?: string[];
}

export type Grid = (Tile | null)[][];

export interface GameResponse {
  room_id: string;
  grid: Grid;
  score: number;
  game_over: boolean;
  won: boolean;
  can_undo: boolean;
  message?: string;
}

export const gameApi = {
  start: async (roomId?: string) => {
    const res = await apiClient.post<GameResponse>('/start', { room_id: roomId });
    return res.data;
  },
  
  move: async (roomId: string, direction: Direction) => {
    const res = await apiClient.post<GameResponse>(`/move/${roomId}`, { direction });
    return res.data;
  },
  
  undo: async (roomId: string, steps: number) => {
    const res = await apiClient.post<GameResponse>(`/undo/${roomId}`, { steps });
    return res.data;
  },
  
  getState: async (roomId: string) => {
    const res = await apiClient.get<GameResponse>(`/state/${roomId}`);
    return res.data;
  },

  reset: async (roomId: string) => {
    const res = await apiClient.post<GameResponse>(`/reset/${roomId}`);
    return res.data;
  }
};
