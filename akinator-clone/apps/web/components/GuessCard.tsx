'use client'

import { GuessResponse } from '@/lib/types'

interface GuessCardProps {
  guess: GuessResponse
  onCorrect: () => void
  onIncorrect: () => void
  loading: boolean
}

export default function GuessCard({
  guess,
  onCorrect,
  onIncorrect,
  loading,
}: GuessCardProps) {
  const confidencePercent = Math.round(guess.confidence * 100)

  return (
    <div className="bg-white rounded-lg shadow-lg p-8 text-center">
      <h2 className="text-3xl font-bold text-purple-600 mb-4">
        {guess.character_name}
      </h2>
      
      <div className="mb-6">
        <div className="text-sm text-gray-600 mb-2">Confidence</div>
        <div className="w-full bg-gray-200 rounded-full h-4">
          <div
            className="bg-purple-600 h-4 rounded-full transition-all"
            style={{ width: `${confidencePercent}%` }}
          />
        </div>
        <div className="text-lg font-semibold text-purple-600 mt-2">
          {confidencePercent}%
        </div>
      </div>

      <p className="text-gray-600 mb-8">
        Is this the character you were thinking of?
      </p>

      <div className="flex gap-4 justify-center">
        <button
          onClick={onCorrect}
          disabled={loading}
          className="px-8 py-3 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
        >
          ✓ Yes, correct!
        </button>
        <button
          onClick={onIncorrect}
          disabled={loading}
          className="px-8 py-3 bg-red-500 hover:bg-red-600 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
        >
          ✗ No, wrong
        </button>
      </div>

      {loading && (
        <p className="mt-4 text-gray-500">Starting new game...</p>
      )}
    </div>
  )
}
