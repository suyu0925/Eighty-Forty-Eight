'use client';

import React, { useEffect, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { GameGrid } from '@/components/GameGrid';
import { UndoControl } from '@/components/UndoControl';
import { useGameStore } from '@/lib/gameState';

function GameContent() {
  const searchParams = useSearchParams();
  const roomId = searchParams.get('room');
  const { initGame, resetGame, move, score, gameOver, won, syncState } = useGameStore();

  useEffect(() => {
    initGame(roomId || undefined);
  }, [initGame, roomId]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      switch (e.key) {
        case 'ArrowUp':
          move('UP');
          break;
        case 'ArrowDown':
          move('DOWN');
          break;
        case 'ArrowLeft':
          move('LEFT');
          break;
        case 'ArrowRight':
          move('RIGHT');
          break;
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [move]);

  // Polling for cross-device sync (optional but good for "Real-time" feel)
  useEffect(() => {
      if (!roomId) return;
      const interval = setInterval(() => {
          syncState();
      }, 2000);
      return () => clearInterval(interval);
  }, [roomId, syncState]);

  return (
    <main className="flex h-screen w-screen flex-col items-center p-4 sm:p-8 bg-[#faf8ef] overflow-hidden">
      <div className="flex flex-col h-full w-full max-w-4xl">
        {/* Header - Fixed Height */}
        <div className="flex-none flex justify-between w-full items-center mb-4 sm:mb-8">
          <div className="flex flex-col">
            <h1 className="text-4xl sm:text-6xl font-bold text-[#776e65]">2048 (8x8)</h1>
            <button
              onClick={() => resetGame()}
              className="mt-2 px-4 py-2 bg-[#8f7a66] text-white rounded font-bold text-sm sm:text-base hover:bg-[#7f6a56] transition-colors w-fit"
            >
              新游戏
            </button>
          </div>
          <div className="bg-[#bbada0] p-2 sm:p-4 rounded text-white min-w-[80px] sm:min-w-[120px] text-center">
            <div className="text-xs sm:text-sm font-bold uppercase">得分</div>
            <div className="text-xl sm:text-2xl font-bold">{score}</div>
          </div>
        </div>

        {/* Game Grid Container - Grow to fill available space */}
        <div className="flex-1 min-h-0 w-full flex items-center justify-center relative">
           <div className="aspect-square h-full max-h-full max-w-full w-auto">
              <GameGrid />
           </div>

           {gameOver && (
              <div className="absolute inset-0 flex items-center justify-center bg-black/50 z-50 rounded-lg">
                <div className="bg-white p-8 rounded shadow-lg text-center">
                  <h2 className="text-4xl font-bold mb-4">游戏结束！</h2>
                  <button 
                    onClick={() => resetGame()}
                    className="px-6 py-3 bg-[#8f7a66] text-white rounded font-bold"
                  >
                    再试一次
                  </button>
                </div>
              </div>
            )}
            
            {won && (
               <div className="absolute top-4 left-1/2 transform -translate-x-1/2 p-4 bg-green-100 text-green-800 rounded shadow-lg z-50">
                 你赢了！继续挑战？
               </div>
            )}
        </div>

        {/* Controls & Footer - Fixed Height */}
        <div className="flex-none flex flex-col items-center mt-4 sm:mt-8 gap-4">
          <UndoControl />
          
          <div className="text-gray-600 text-xs sm:text-sm text-center">
             <p>使用方向键移动方块。</p>
             <p className="truncate max-w-[90vw]">
                分享链接: <span className="select-all bg-white px-1 rounded border">{typeof window !== 'undefined' ? window.location.href : ''}</span>
             </p>
          </div>
        </div>
      </div>
    </main>
  );
}

export default function Home() {
  return (
    <Suspense fallback={<div>Loading game...</div>}>
      <GameContent />
    </Suspense>
  );
}
