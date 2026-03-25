'use client'

import { useState } from 'react'
import { gameApi } from '@/lib/api'
import {
  GameStartResponse,
  GameAnswerResponse,
  GuessResponse,
  AnswerType,
  Question,
  AnsweredQuestion,
} from '@/lib/types'

type GamePhase = 'start' | 'question' | 'result'

const ANSWER_LABELS: Record<AnswerType, string> = {
  yes: 'Có',
  no: 'Không',
  probably: 'Có lẽ',
  probably_not: 'Chắc là không',
  unknown: 'Không biết',
}

export default function GamePage() {
  const [phase, setPhase] = useState<GamePhase>('start')
  const [gameId, setGameId] = useState<string>('')
  const [question, setQuestion] = useState<Question | null>(null)
  const [questionCount, setQuestionCount] = useState(0)
  const [totalCandidates, setTotalCandidates] = useState<number | null>(null)
  const [history, setHistory] = useState<AnsweredQuestion[]>([])
  const [guess, setGuess] = useState<GuessResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [status, setStatus] = useState<{ msg: string; type: 'info' | 'success' | 'error' } | null>(null)

  const showStatus = (msg: string, type: 'info' | 'success' | 'error' = 'info') => {
    setStatus({ msg, type })
    setTimeout(() => setStatus(null), 3000)
  }

  const startGame = async () => {
    setLoading(true)
    try {
      const data: GameStartResponse = await gameApi.start()
      setGameId(data.game_id)
      setQuestion(data.first_question)
      setQuestionCount(1)
      setTotalCandidates(null)
      setHistory([])
      setGuess(null)
      setPhase('question')
      showStatus('Trò chơi bắt đầu! Hãy trả lời các câu hỏi.', 'success')
    } catch {
      showStatus('Không thể bắt đầu trò chơi. Vui lòng thử lại.', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleAnswer = async (answer: AnswerType) => {
    if (!gameId || !question) return
    setLoading(true)

    // Add to history
    const newHistory: AnsweredQuestion[] = [...history, { question, answer }]
    setHistory(newHistory)

    try {
      const data: GameAnswerResponse = await gameApi.answer(gameId, question.id, answer)
      setQuestionCount(q => q + 1)
      setTotalCandidates(data.total_candidates)

      if (data.ready_to_guess) {
        // Trigger guess immediately
        await triggerGuess()
      } else if (data.next_question) {
        setQuestion(data.next_question)
        if (data.is_reconsideration) {
          showStatus(
            '⚠️ Câu hỏi tiếp theo mâu thuẫn với câu trả lời trước. Hãy xem lại câu này!',
            'info'
          )
        } else {
          showStatus(`Đã ghi nhận. Còn ${data.total_candidates} nhân vật tiềm năng.`, 'success')
        }
      } else {
        showStatus('Không còn câu hỏi nào nữa.', 'info')
        await triggerGuess()
      }
    } catch {
      showStatus('Lỗi khi xử lý câu trả lời. Thử lại.', 'error')
      // Revert history on error
      setHistory(history)
    } finally {
      setLoading(false)
    }
  }

  const triggerGuess = async () => {
    try {
      const data: GuessResponse = await gameApi.guess(gameId)
      setGuess(data)
      setPhase('result')
      showStatus('Trò chơi hoàn tất!', 'success')
    } catch {
      showStatus('Lỗi khi đoán nhân vật.', 'error')
    }
  }

  const handleGuessResult = async (correct: boolean) => {
    try {
      await gameApi.guessFeedback(gameId, correct)
    } catch {
      // ignore
    }
    // Back to start
    setPhase('start')
  }

  const statusColors = {
    info: { bg: '#d1ecf1', color: '#0c5460', border: '#bee5eb' },
    success: { bg: '#d4edda', color: '#155724', border: '#c3e6cb' },
    error: { bg: '#f8d7da', color: '#721c24', border: '#f5c6cb' },
  }

  return (
    <div style={{ background: '#f5f5f5', minHeight: '100vh', padding: '20px' }}>
      <div style={{ maxWidth: 700, margin: '0 auto' }}>
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h1 className="text-3xl font-bold mb-4">🎯 Akinator Clone</h1>

          {/* Game Status Panel */}
          <div style={{ background: '#f8f9fa', borderRadius: 8, padding: 16, marginBottom: 20 }}>
            <div><strong>Trạng thái:</strong> {phase === 'start' ? 'Chưa bắt đầu' : phase === 'question' ? 'Đang chơi' : 'Hoàn tất'}</div>
            <div><strong>Số câu đã hỏi:</strong> {questionCount}</div>
            <div><strong>Nhân vật còn lại:</strong> {totalCandidates !== null ? totalCandidates : '–'}</div>
          </div>

          {/* Status Message */}
          {status && (
            <div style={{
              ...statusColors[status.type],
              borderRadius: 6,
              padding: '10px 14px',
              marginBottom: 16,
              border: `1px solid ${statusColors[status.type].border}`,
              fontSize: 14,
            }}>
              {status.msg}
            </div>
          )}

          {/* Start Section */}
          {phase === 'start' && (
            <div className="text-center py-4">
              <p className="text-gray-500 mb-6">Hãy nghĩ đến một nhân vật (thật hoặc hư cấu), tôi sẽ cố gắng đoán!</p>
              <button
                onClick={startGame}
                disabled={loading}
                style={{
                  background: loading ? '#aaa' : '#007bff',
                  color: 'white',
                  padding: '14px 32px',
                  fontSize: 18,
                  border: 'none',
                  borderRadius: 8,
                  cursor: loading ? 'not-allowed' : 'pointer',
                }}
              >
                {loading ? 'Đang tải...' : '🚀 Bắt đầu trò chơi mới'}
              </button>
            </div>
          )}

          {/* Question Section */}
          {phase === 'question' && question && (
            <div>
              {question.is_reconsideration && (
                <div style={{
                  background: '#fff3cd',
                  border: '1px solid #ffc107',
                  borderRadius: 8,
                  padding: '12px 16px',
                  marginBottom: 16,
                  color: '#856404',
                  fontWeight: 500,
                }}>
                  ⚠️ Câu trả lời này có thể mâu thuẫn với câu hỏi sau. Vui lòng xem lại:
                </div>
              )}

              <div style={{ fontSize: 22, margin: '16px 0 24px', color: '#333', fontWeight: 500 }}>
                {question.text_vi}
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                {([
                  { answer: 'yes' as AnswerType, label: 'Có 👍', bg: '#4CAF50', hover: '#45a049' },
                  { answer: 'no' as AnswerType, label: 'Không 👎', bg: '#f44336', hover: '#da190b' },
                  { answer: 'probably' as AnswerType, label: 'Có lẽ 🤔', bg: '#2196F3', hover: '#1976D2' },
                  { answer: 'probably_not' as AnswerType, label: 'Chắc là không 😐', bg: '#ff9800', hover: '#e68900' },
                  { answer: 'unknown' as AnswerType, label: 'Không biết ❓', bg: '#9e9e9e', hover: '#757575' },
                ] as const).map(({ answer, label, bg }) => (
                  <button
                    key={answer}
                    onClick={() => handleAnswer(answer)}
                    disabled={loading}
                    style={{
                      background: loading ? '#aaa' : bg,
                      color: 'white',
                      padding: '12px 20px',
                      fontSize: 16,
                      border: 'none',
                      borderRadius: 6,
                      cursor: loading ? 'not-allowed' : 'pointer',
                      textAlign: 'left',
                      transition: 'background-color 0.2s',
                    }}
                  >
                    {label}
                  </button>
                ))}
              </div>

              {/* Answer History */}
              {history.length > 0 && (
                <div style={{ marginTop: 24 }}>
                  <h3 style={{ fontSize: 14, color: '#888', marginBottom: 8 }}>Câu trả lời trước đó:</h3>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
                    {history.slice(-5).map((item, idx) => (
                      <div key={idx} style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        fontSize: 13,
                        padding: '6px 10px',
                        background: '#f8f9fa',
                        borderRadius: 4,
                        color: '#555',
                      }}>
                        <span>{item.question.text_vi}</span>
                        <span style={{ fontWeight: 600, color: '#333' }}>{ANSWER_LABELS[item.answer]}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Result Section */}
          {phase === 'result' && guess && (
            <div>
              <h2 className="text-2xl font-bold text-center mb-2">🎉 Trò chơi hoàn tất!</h2>

              <div style={{
                background: '#f8f9fa',
                borderRadius: 10,
                padding: 24,
                textAlign: 'center',
                margin: '16px 0',
              }}>
                <div style={{ fontSize: 14, color: '#888', marginBottom: 8 }}>Tôi nghĩ đó là:</div>
                <div style={{ fontSize: 32, fontWeight: 'bold', color: '#007bff', marginBottom: 12 }}>
                  {guess.character_name}
                </div>
                <div style={{ fontSize: 14, color: '#666', marginBottom: 8 }}>Độ tự tin</div>
                <div style={{
                  background: '#e9ecef',
                  borderRadius: 99,
                  height: 16,
                  overflow: 'hidden',
                  margin: '0 auto',
                  maxWidth: 300,
                }}>
                  <div style={{
                    background: '#007bff',
                    height: '100%',
                    width: `${Math.round(guess.confidence * 100)}%`,
                    transition: 'width 0.8s ease',
                  }} />
                </div>
                <div style={{ fontSize: 20, fontWeight: 700, color: '#007bff', marginTop: 8 }}>
                  {Math.round(guess.confidence * 100)}%
                </div>
              </div>

              <p className="text-center text-gray-600 mb-4">Tôi đoán đúng không?</p>

              <div style={{ display: 'flex', gap: 12, justifyContent: 'center', marginBottom: 16 }}>
                <button
                  onClick={() => handleGuessResult(true)}
                  style={{
                    background: '#4CAF50', color: 'white',
                    padding: '12px 28px', fontSize: 16, border: 'none',
                    borderRadius: 6, cursor: 'pointer',
                  }}
                >
                  ✓ Đúng rồi!
                </button>
                <button
                  onClick={() => handleGuessResult(false)}
                  style={{
                    background: '#f44336', color: 'white',
                    padding: '12px 28px', fontSize: 16, border: 'none',
                    borderRadius: 6, cursor: 'pointer',
                  }}
                >
                  ✗ Sai rồi
                </button>
              </div>

              <div className="text-center">
                <button
                  onClick={startGame}
                  disabled={loading}
                  style={{
                    background: '#007bff', color: 'white',
                    padding: '12px 24px', fontSize: 16, border: 'none',
                    borderRadius: 6, cursor: 'pointer', marginTop: 8,
                  }}
                >
                  🔄 Chơi lại
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
