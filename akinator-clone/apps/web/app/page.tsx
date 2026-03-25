'use client'

export default function Home() {
  return (
    <main className="min-h-screen flex items-center justify-center p-4" style={{ background: '#f5f5f5' }}>
      <div className="bg-white rounded-xl shadow-lg p-8 w-full max-w-xl text-center">
        <h1 className="text-4xl font-bold mb-2">🎯 Akinator Clone</h1>
        <p className="text-gray-500 mb-8 text-lg">
          Nghĩ đến một nhân vật, tôi sẽ đoán xem đó là ai!
        </p>
        <a
          href="/game"
          className="inline-block px-8 py-4 text-white text-lg font-semibold rounded-lg transition-colors"
          style={{ backgroundColor: '#007bff' }}
        >
          🚀 Bắt đầu chơi
        </a>
      </div>
    </main>
  )
}
