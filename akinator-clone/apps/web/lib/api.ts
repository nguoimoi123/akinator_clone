import axios, { AxiosInstance } from 'axios'
import {
  GameStartResponse,
  GameAnswerResponse,
  GuessResponse,
  AnswerType,
} from './types'

// All requests go through the Next.js proxy (/api/proxy → localhost:8000)
const api: AxiosInstance = axios.create({
  baseURL: '/api/proxy',
  headers: {
    'Content-Type': 'application/json',
  },
})

export const gameApi = {
  start: async (): Promise<GameStartResponse> => {
    const response = await api.post('/game/start', { user_id: 'player_' + Date.now() })
    return response.data
  },

  answer: async (
    gameId: string,
    questionId: number,
    answer: AnswerType
  ): Promise<GameAnswerResponse> => {
    const response = await api.post('/game/answer', {
      game_id: gameId,
      question_id: questionId,
      answer,
    })
    return response.data
  },

  guess: async (gameId: string): Promise<GuessResponse> => {
    const response = await api.post('/game/guess', null, {
      params: { game_id: gameId },
    })
    return response.data
  },

  guessFeedback: async (
    gameId: string,
    correct: boolean,
    correctCharacterId?: number
  ) => {
    const response = await api.post('/game/guess-feedback', {
      game_id: gameId,
      correct,
      correct_character_id: correctCharacterId,
    })
    return response.data
  },
}
