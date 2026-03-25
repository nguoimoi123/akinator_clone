'use client'

import { useState, useEffect } from 'react'
import { gameApi } from '@/lib/api'
import {
  GameStartResponse,
  GameAnswerResponse,
  GuessResponse,
  AnswerType,
  Question,
} from '@/lib/types'
import QuestionCard from './QuestionCard'
import GuessCard from './GuessCard'
import CandidateList from './CandidateList'

type GamePhase = 'loading' | 'question' | 'guessing' | 'result'

export default function GamePage() {
  const [phase, setPhase] = useState<GamePhase>('loading')
  const [gameId, setGameId] = useState<string>('')
  const [question, setQuestion] = useState<Question | null>(null)
  const [guess, setGuess] = useState<GuessResponse | null>(null)
  const [candidates, setCandidates] = useState<any[]>([])
  const [questionCount, setQuestionCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    startGame()
  }, [])

  const startGame = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await gameApi.start()
      setGameId(data.game_id)
      setQuestion(data.first_question)
      setCandidates([])
      setQuestionCount(0)
      setPhase('question')
    } catch (err) {
      setError('Failed to start game')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleAnswer = async (answer: AnswerType) => {
    if (!gameId || !question) return

    setLoading(true)
    setError(null)
    try {
      const data = await gameApi.answer(gameId, question.id, answer)
      
      setQuestionCount(data.question_count)
      setCandidates(data.top_candidates)

      if (data.ready_to_guess) {
        setPhase('guessing')
      } else if (data.next_question) {
        setQuestion(data.next_question)
      }
    } catch (err) {
      setError('Failed to process answer')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const makeGuess = async () => {
    if (!gameId) return

    setLoading(true)
    setError(null)
    try {
      const data = await gameApi.guess(gameId)
      setGuess(data)
      setPhase('result')
    } catch (err) {
      setError('Failed to make guess')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleGuessResult = async (correct: boolean) => {
    if (!gameId) return

    try {
      await gameApi.guessFeedback(gameId, correct)
      // Reset for new game
      await new Promise(resolve => setTimeout(resolve, 1500))
      startGame()
    } catch (err) {
      console.error(err)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-purple-50 to-blue-50 p-4">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-4xl font-bold text-center text-purple-600 mb-8">
          Akinator
        </h1>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        {phase === 'loading' && (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading game...</p>
          </div>
        )}

        {phase === 'question' && question && (
          <>
            <QuestionCard
              question={question}
              questionCount={questionCount}
              onAnswer={handleAnswer}
              loading={loading}
            />
            {candidates.length > 0 && <CandidateList candidates={candidates} />}
          </>
        )}

        {phase === 'guessing' && (
          <div className="text-center py-8">
            <p className="text-lg text-gray-600 mb-4">
              I have enough information to make a guess!
            </p>
            <button
              onClick={makeGuess}
              disabled={loading}
              className="px-8 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:bg-gray-400 transition"
            >
              {loading ? 'Making guess...' : 'Make Guess'}
            </button>
          </div>
        )}

        {phase === 'result' && guess && (
          <GuessCard
            guess={guess}
            onCorrect={() => handleGuessResult(true)}
            onIncorrect={() => handleGuessResult(false)}
            loading={loading}
          />
        )}
      </div>
    </div>
  )
}
