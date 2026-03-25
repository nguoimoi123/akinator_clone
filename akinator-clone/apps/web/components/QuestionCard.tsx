'use client'

import { Question, AnswerType } from '@/lib/types'

interface QuestionCardProps {
  question: Question
  questionCount: number
  onAnswer: (answer: AnswerType) => void
  loading: boolean
}

export default function QuestionCard({
  question,
  questionCount,
  onAnswer,
  loading,
}: QuestionCardProps) {
  return (
    <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
      <div className="text-sm text-gray-500 mb-4">
        Question {questionCount + 1}
      </div>
      <h2 className="text-2xl font-bold text-gray-800 mb-8">
        {question.text_vi}
      </h2>

      <div className="grid grid-cols-1 gap-3">
        <button
          onClick={() => onAnswer('yes')}
          disabled={loading}
          className="w-full py-3 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
        >
          ✓ Có
        </button>
        <button
          onClick={() => onAnswer('no')}
          disabled={loading}
          className="w-full py-3 bg-red-500 hover:bg-red-600 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
        >
          ✗ Không
        </button>
        <button
          onClick={() => onAnswer('probably')}
          disabled={loading}
          className="w-full py-3 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
        >
          ~ Có lẽ
        </button>
        <button
          onClick={() => onAnswer('probably_not')}
          disabled={loading}
          className="w-full py-3 bg-yellow-500 hover:bg-yellow-600 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
        >
          ~ Chắc là không
        </button>
        <button
          onClick={() => onAnswer('unknown')}
          disabled={loading}
          className="w-full py-3 bg-gray-500 hover:bg-gray-600 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
        >
          ? Không biết
        </button>
      </div>
    </div>
  )
}
