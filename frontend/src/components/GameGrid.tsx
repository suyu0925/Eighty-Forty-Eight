import React, { useMemo } from 'react';
import { Tile } from './Tile';
import { useGameStore } from '@/lib/gameState';
import { AnimatePresence } from 'framer-motion';

export const GameGrid: React.FC = () => {
  const { grid } = useGameStore();

  // Flatten tiles for absolute positioning
  const tiles = useMemo(() => {
    const activeTiles: Array<{ tile: any; row: number; col: number }> = [];
    grid.forEach((row, rowIndex) => {
      row.forEach((tile, colIndex) => {
        if (tile) {
          activeTiles.push({ tile, row: rowIndex, col: colIndex });
        }
      });
    });
    return activeTiles;
  }, [grid]);

  return (
    <div className="relative bg-game-grid p-2 sm:p-4 rounded-lg w-full h-full">
      <div className="relative w-full h-full">
        {/* Background Grid */}
        <div className="grid grid-cols-8 grid-rows-[repeat(8,minmax(0,1fr))] gap-1 sm:gap-2 w-full h-full absolute inset-0 z-0">
          {Array.from({ length: 64 }).map((_, i) => (
            <div 
              key={i} 
              className="bg-game-empty rounded w-full h-full"
            />
          ))}
        </div>

        {/* Tiles Layer */}
        <div className="grid grid-cols-8 grid-rows-[repeat(8,minmax(0,1fr))] gap-1 sm:gap-2 w-full h-full absolute inset-0 z-10 pointer-events-none">
          <AnimatePresence>
            {tiles.map(({ tile, row, col }) => (
              <Tile 
                key={tile.id} 
                tile={tile} 
                row={row} 
                col={col} 
              />
            ))}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
};
