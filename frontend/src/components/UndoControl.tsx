import React from 'react';
import { useGameStore } from '@/lib/gameState';
import { Undo2 } from 'lucide-react';

export const UndoControl: React.FC = () => {
  const { undo, canUndo, isLoading } = useGameStore();

  return (
    <div className="flex gap-4 mt-6">
      <button
        onClick={() => undo(1)}
        disabled={!canUndo || isLoading}
        className="flex items-center gap-2 px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 disabled:opacity-50"
      >
        <Undo2 size={16} /> 撤销 1 步
      </button>
      <button
        onClick={() => undo(3)}
        disabled={!canUndo || isLoading}
        className="flex items-center gap-2 px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 disabled:opacity-50"
      >
        <Undo2 size={16} /> 撤销 3 步
      </button>
      <button
        onClick={() => undo(5)}
        disabled={!canUndo || isLoading}
        className="flex items-center gap-2 px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 disabled:opacity-50"
      >
        <Undo2 size={16} /> 撤销 5 步
      </button>
    </div>
  );
};
