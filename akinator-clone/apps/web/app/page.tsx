'use client'

import { useRouter } from 'next/navigation'

export default function Home() {
  const router = useRouter()

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #0f0c29, #302b63, #24243e)',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      fontFamily: 'Arial, sans-serif',
      textAlign: 'center',
      padding: 24,
    }}>
      <div style={{ fontSize: 100, marginBottom: 12 }}>🧞</div>
      <h1 style={{ color: '#fff', fontSize: 42, fontWeight: 'bold', margin: '0 0 8px' }}>Akinator</h1>
      <p style={{ color: '#a89cc8', fontSize: 17, margin: '0 0 40px', lineHeight: 1.5 }}>
        Nghĩ đến một nhân vật thật hoặc hư cấu.<br />
        Tôi sẽ đoán ra người đó!
      </p>

      <button
        onClick={() => router.push('/game')}
        style={{
          background: 'linear-gradient(90deg, #f39c12, #e74c3c)',
          color: '#fff',
          border: 'none',
          borderRadius: 50,
          padding: '18px 60px',
          fontSize: 22,
          fontWeight: 'bold',
          cursor: 'pointer',
          boxShadow: '0 4px 24px rgba(231,76,60,0.45)',
          letterSpacing: 1,
        }}
      >
        Bắt đầu chơi
      </button>

      <p style={{ color: '#6c5fa8', fontSize: 13, marginTop: 32 }}>
        150 nhân vật · 100 câu hỏi · Tiếng Việt
      </p>
    </div>
  )
}
