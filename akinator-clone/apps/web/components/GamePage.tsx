'use client'

import { useState } from 'react'
import { gameApi } from '@/lib/api'
import { GameStartResponse, GameAnswerResponse, GuessResponse, AnswerType, Question, AnsweredQuestion } from '@/lib/types'

type Phase = 'start' | 'loading' | 'question' | 'guessing' | 'result'

const ANSWERS: { value: AnswerType; label: string; bg: string; hover: string }[] = [
  { value: 'yes',          label: '✅ Có',             bg: '#27ae60', hover: '#1e8449' },
  { value: 'no',           label: '❌ Không',          bg: '#e74c3c', hover: '#c0392b' },
  { value: 'unknown',      label: '🤷 Không biết',    bg: '#7f8c8d', hover: '#626567' },
  { value: 'probably',     label: '🟡 Có lẽ',         bg: '#d4ac0d', hover: '#b7950b' },
  { value: 'probably_not', label: '🟠 Chắc là không', bg: '#e67e22', hover: '#ca6f1e' },
]

const ANSWER_LABELS: Record<AnswerType, string> = {
  yes: 'Có', no: 'Không', unknown: 'Không biết', probably: 'Có lẽ', probably_not: 'Chắc là không',
}

export default function GamePage() {
  const [phase, setPhase] = useState<Phase>('start')
  const [gameId, setGameId] = useState('')
  const [question, setQuestion] = useState<Question | null>(null)
  const [questionCount, setQuestionCount] = useState(0)
  const [totalCandidates, setTotalCandidates] = useState<number | null>(null)
  const [history, setHistory] = useState<AnsweredQuestion[]>([])
  const [guess, setGuess] = useState<GuessResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isReconsideration, setIsReconsideration] = useState(false)

  const startGame = async () => {
    setPhase('loading')
    setError(null)
    setHistory([])
    setGuess(null)
    setQuestionCount(0)
    setTotalCandidates(null)

    try {
      const data: GameStartResponse = await gameApi.start()
      setGameId(data.game_id)
      setQuestion(data.first_question)
      setQuestionCount(1)
      setIsReconsideration(false)
      setPhase('question')
    } catch (e: any) {
      setError('Không thể kết nối đến máy chủ. Vui lòng thử lại.')
      setPhase('start')
    }
  }

  const handleAnswer = async (answer: AnswerType) => {
    if (!gameId || !question) return
    setPhase('loading')
    setError(null)

    const newHistory = [...history, { question, answer }]
    setHistory(newHistory)

    try {
      const data: GameAnswerResponse = await gameApi.answer(gameId, question.id, answer)
      setTotalCandidates(data.total_candidates)

      if (data.ready_to_guess) {
        setPhase('guessing')
        await doGuess(data)
      } else if (data.next_question) {
        setQuestion(data.next_question)
        setQuestionCount(q => q + 1)
        setIsReconsideration(data.is_reconsideration)
        setPhase('question')
      } else {
        setPhase('guessing')
        await doGuess(data)
      }
    } catch {
      setError('Lỗi xử lý câu trả lời. Vui lòng thử lại.')
      setPhase('question')
    }
  }

  const doGuess = async (_data?: GameAnswerResponse) => {
    try {
      const result = await gameApi.guess(gameId)
      setGuess(result)
      setPhase('result')
    } catch {
      setError('Lỗi khi đoán nhân vật.')
      setPhase('question')
    }
  }

  const handleFeedback = async (correct: boolean) => {
    try { await gameApi.guessFeedback(gameId, correct) } catch {}
    setPhase('start')
  }

  const progress = Math.min((questionCount / 20) * 100, 100)

  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #0f0c29, #302b63, #24243e)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: 'Arial, sans-serif', padding: 16 }}>

      {/* === START SCREEN === */}
      {phase === 'start' && (
        <div style={{ textAlign: 'center', maxWidth: 480, width: '100%' }}>
          <div style={{ fontSize: 90, marginBottom: 8 }}>🧞</div>
          <h1 style={{ color: '#fff', fontSize: 38, fontWeight: 'bold', margin: '0 0 8px' }}>Akinator</h1>
          <p style={{ color: '#a89cc8', fontSize: 16, marginBottom: 32 }}>
            Nghĩ đến một nhân vật thật hoặc hư cấu.<br />Tôi sẽ đoán ra người đó!
          </p>
          {error && (
            <div style={{ background: '#e74c3c', color: '#fff', borderRadius: 8, padding: '10px 16px', marginBottom: 16, fontSize: 14 }}>
              {error}
            </div>
          )}
          <button onClick={startGame} style={{ background: 'linear-gradient(90deg,#f39c12,#e74c3c)', color: '#fff', border: 'none', borderRadius: 50, padding: '16px 48px', fontSize: 20, fontWeight: 'bold', cursor: 'pointer', boxShadow: '0 4px 20px rgba(231,76,60,0.4)' }}>
            Bắt đầu chơi
          </button>
          <p style={{ color: '#6c5fa8', fontSize: 13, marginTop: 24 }}>150 nhân vật · 100 câu hỏi</p>
        </div>
      )}

      {/* === LOADING === */}
      {phase === 'loading' && (
        <div style={{ textAlign: 'center', color: '#a89cc8' }}>
          <div style={{ fontSize: 60, marginBottom: 16, animation: 'spin 1s linear infinite' }}>🧞</div>
          <p style={{ fontSize: 18 }}>Đang suy nghĩ...</p>
        </div>
      )}

      {/* === QUESTION SCREEN === */}
      {phase === 'question' && question && (
        <div style={{ width: '100%', maxWidth: 600 }}>
          {/* Header */}
          <div style={{ textAlign: 'center', marginBottom: 20 }}>
            <div style={{ fontSize: 52 }}>🧞</div>
            <h2 style={{ color: '#fff', fontSize: 22, margin: '4px 0 0', fontWeight: 'bold' }}>Akinator</h2>
          </div>

          {/* Stats bar */}
          <div style={{ display: 'flex', justifyContent: 'space-between', color: '#a89cc8', fontSize: 13, marginBottom: 10, padding: '0 4px' }}>
            <span>Câu hỏi #{questionCount}</span>
            {totalCandidates !== null && <span>Còn {totalCandidates} ứng viên</span>}
          </div>

          {/* Progress bar */}
          <div style={{ background: 'rgba(255,255,255,0.1)', borderRadius: 99, height: 6, marginBottom: 20, overflow: 'hidden' }}>
            <div style={{ background: 'linear-gradient(90deg,#f39c12,#e74c3c)', height: '100%', width: `${progress}%`, transition: 'width 0.4s' }} />
          </div>

          {/* Reconsideration banner */}
          {isReconsideration && (
            <div style={{ background: 'rgba(243,156,18,0.2)', border: '1px solid #f39c12', borderRadius: 8, padding: '10px 14px', marginBottom: 14, color: '#f39c12', fontSize: 14 }}>
              ⚠️ Câu trả lời này có thể mâu thuẫn với câu trước. Hãy xem lại!
            </div>
          )}

          {/* Question card */}
          <div style={{ background: 'rgba(255,255,255,0.07)', backdropFilter: 'blur(8px)', border: '1px solid rgba(255,255,255,0.12)', borderRadius: 16, padding: '28px 24px', marginBottom: 20 }}>
            <p style={{ color: '#e0d7f5', fontSize: 22, fontWeight: 500, margin: 0, lineHeight: 1.4, textAlign: 'center' }}>
              {question.text_vi}
            </p>
          </div>

          {/* Answer buttons */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {ANSWERS.map(({ value, label, bg }) => (
              <button
                key={value}
                onClick={() => handleAnswer(value)}
                style={{
                  background: bg,
                  color: '#fff',
                  border: 'none',
                  borderRadius: 10,
                  padding: '13px 20px',
                  fontSize: 16,
                  fontWeight: 600,
                  cursor: 'pointer',
                  textAlign: 'left',
                  transition: 'transform 0.1s, opacity 0.1s',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.3)',
                }}
                onMouseOver={e => { (e.currentTarget as HTMLElement).style.transform = 'scale(1.02)' }}
                onMouseOut={e => { (e.currentTarget as HTMLElement).style.transform = 'scale(1)' }}
              >
                {label}
              </button>
            ))}
          </div>

          {/* History */}
          {history.length > 0 && (
            <div style={{ marginTop: 24, borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: 16 }}>
              <p style={{ color: '#6c5fa8', fontSize: 13, marginBottom: 8 }}>Câu trả lời gần đây:</p>
              {history.slice(-4).map((item, i) => (
                <div key={i} style={{ display: 'flex', justifyContent: 'space-between', padding: '5px 0', borderBottom: '1px solid rgba(255,255,255,0.05)', fontSize: 13 }}>
                  <span style={{ color: '#a89cc8' }}>{item.question.text_vi}</span>
                  <span style={{ color: '#f39c12', fontWeight: 600, marginLeft: 12, flexShrink: 0 }}>{ANSWER_LABELS[item.answer]}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* === GUESSING === */}
      {phase === 'guessing' && (
        <div style={{ textAlign: 'center', color: '#a89cc8' }}>
          <div style={{ fontSize: 70, marginBottom: 16 }}>🔮</div>
          <p style={{ fontSize: 20, color: '#fff' }}>Tôi đang đoán...</p>
        </div>
      )}

      {/* === RESULT SCREEN === */}
      {phase === 'result' && guess && (
        <div style={{ width: '100%', maxWidth: 520, textAlign: 'center' }}>
          <div style={{ fontSize: 60, marginBottom: 12 }}>🎉</div>
          <h2 style={{ color: '#f39c12', fontSize: 22, margin: '0 0 6px' }}>Tôi nghĩ đó là...</h2>

          <div style={{ background: 'rgba(255,255,255,0.07)', border: '2px solid rgba(243,156,18,0.5)', borderRadius: 16, padding: '28px 24px', margin: '16px 0 20px' }}>
            <div style={{ fontSize: 38, fontWeight: 'bold', color: '#fff', marginBottom: 16 }}>
              {guess.character_name}
            </div>

            <p style={{ color: '#a89cc8', fontSize: 14, marginBottom: 10 }}>Độ tự tin</p>
            <div style={{ background: 'rgba(255,255,255,0.1)', borderRadius: 99, height: 14, overflow: 'hidden', marginBottom: 8 }}>
              <div style={{
                background: 'linear-gradient(90deg,#f39c12,#e74c3c)',
                height: '100%',
                width: `${Math.round(guess.confidence * 100)}%`,
                transition: 'width 1s ease',
                borderRadius: 99,
              }} />
            </div>
            <div style={{ color: '#f39c12', fontSize: 28, fontWeight: 'bold' }}>
              {Math.round(guess.confidence * 100)}%
            </div>
          </div>

          <p style={{ color: '#a89cc8', marginBottom: 20, fontSize: 16 }}>Tôi đoán đúng không?</p>

          <div style={{ display: 'flex', gap: 12, justifyContent: 'center', marginBottom: 16 }}>
            <button
              onClick={() => handleFeedback(true)}
              style={{ background: '#27ae60', color: '#fff', border: 'none', borderRadius: 50, padding: '12px 32px', fontSize: 16, fontWeight: 'bold', cursor: 'pointer' }}
            >
              ✅ Đúng rồi!
            </button>
            <button
              onClick={() => handleFeedback(false)}
              style={{ background: '#e74c3c', color: '#fff', border: 'none', borderRadius: 50, padding: '12px 32px', fontSize: 16, fontWeight: 'bold', cursor: 'pointer' }}
            >
              ❌ Sai rồi
            </button>
          </div>

          <button
            onClick={startGame}
            style={{ background: 'transparent', color: '#6c5fa8', border: '1px solid #6c5fa8', borderRadius: 50, padding: '10px 28px', fontSize: 14, cursor: 'pointer' }}
          >
            🔄 Chơi lại
          </button>

          {/* Summary */}
          {history.length > 0 && (
            <div style={{ marginTop: 28, textAlign: 'left', borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: 20 }}>
              <p style={{ color: '#6c5fa8', fontSize: 13, marginBottom: 10 }}>Tóm tắt {history.length} câu đã hỏi:</p>
              <div style={{ maxHeight: 180, overflowY: 'auto' }}>
                {history.map((item, i) => (
                  <div key={i} style={{ display: 'flex', justifyContent: 'space-between', padding: '5px 0', borderBottom: '1px solid rgba(255,255,255,0.05)', fontSize: 13 }}>
                    <span style={{ color: '#a89cc8' }}>{i + 1}. {item.question.text_vi}</span>
                    <span style={{ color: '#f39c12', fontWeight: 600, marginLeft: 12, flexShrink: 0 }}>{ANSWER_LABELS[item.answer]}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <style jsx global>{`
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        * { box-sizing: border-box; }
        button:active { transform: scale(0.97) !important; }
      `}</style>
    </div>
  )
}
