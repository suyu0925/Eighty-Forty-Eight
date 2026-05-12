import React from 'react';
import { motion } from 'framer-motion';
import { Tile as TileType } from '@/lib/apiClient';
import clsx from 'clsx';

interface TileProps {
  tile: TileType;
  row: number;
  col: number;
}

const getColors = (value: number) => {
  const colors: Record<number, string> = {
    2: 'bg-yellow-100 text-gray-800',
    4: 'bg-yellow-200 text-gray-800',
    8: 'bg-orange-300 text-white',
    16: 'bg-orange-400 text-white',
    32: 'bg-orange-500 text-white',
    64: 'bg-orange-600 text-white',
    128: 'bg-yellow-400 text-white text-3xl',
    256: 'bg-yellow-500 text-white text-3xl',
    512: 'bg-yellow-600 text-white text-3xl',
    1024: 'bg-yellow-700 text-white text-2xl',
    2048: 'bg-yellow-800 text-white text-2xl',
    4096: 'bg-red-500 text-white text-2xl',
    8192: 'bg-red-600 text-white text-xl',
  };
  return colors[value] || 'bg-black text-white';
};

export const Tile: React.FC<TileProps> = ({ tile, row, col }) => {
  return (
    <motion.div
      layout
      transition={{ 
        type: 'spring', 
        stiffness: 400, // Faster spring
        damping: 30 
      }}
      style={{
        gridColumnStart: col + 1,
        gridRowStart: row + 1,
      }}
      className="w-full h-full z-10 relative flex items-center justify-center p-[2px]" // Added padding to separate tiles slightly inside their cells if needed, or remove
    >
      <motion.div
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        exit={{ scale: 0 }}
        transition={{ 
          type: 'spring', 
          stiffness: 400, 
          damping: 30 
        }}
        className={clsx(
          'flex items-center justify-center rounded font-bold shadow-sm',
          'w-full h-full select-none overflow-hidden', // Ensure content doesn't expand size
          getColors(tile.value),
          tile.value > 100 ? 'text-2xl sm:text-3xl' : 'text-3xl sm:text-4xl' // Responsive text size
        )}
      >
        {tile.value}
      </motion.div>
    </motion.div>
  );
};
