'use client'

import { Character } from '@/lib/types'

interface CandidateListProps {
  candidates: Character[]
}

export default function CandidateList({ candidates }: CandidateListProps) {
  if (candidates.length === 0) return null

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Top Candidates ({candidates.length})
      </h3>
      <div className="space-y-2">
        {candidates.slice(0, 5).map((candidate) => (
          <div key={candidate.id} className="flex items-center justify-between">
            <span className="text-gray-700">{candidate.name}</span>
            <div className="flex items-center gap-2">
              <div className="w-24 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-purple-600 h-2 rounded-full"
                  style={{ width: `${candidate.score * 100}%` }}
                />
              </div>
              <span className="text-sm text-gray-600 w-10 text-right">
                {Math.round(candidate.score * 100)}%
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
