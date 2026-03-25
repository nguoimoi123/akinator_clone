export interface Question {
  id: number
  attribute_key: string
  operator: string
  target_value: string | null
  text_vi: string
  text_en: string
  weight: number
  enabled: boolean
  is_reconsideration: boolean
}

export interface Character {
  id: number
  name: string
  score: number
  eliminated: boolean
}

export interface GameStartResponse {
  game_id: string
  session_id: string
  first_question: Question
  total_questions_available: number
}

export interface GameAnswerResponse {
  question_count: number
  next_question: Question | null
  top_candidates: Character[]
  ready_to_guess: boolean
  total_candidates: number
  is_reconsideration: boolean
}

export interface GuessResponse {
  character_id: number
  character_name: string
  confidence: number
}

export type AnswerType = 'yes' | 'no' | 'probably' | 'probably_not' | 'unknown'

export interface AnsweredQuestion {
  question: Question
  answer: AnswerType
}
