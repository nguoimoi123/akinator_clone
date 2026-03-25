'use client'

export default function Home() {
  return (
    <main className="min-h-screen flex items-center justify-center p-4">
      <div className="text-center">
        <h1 className="text-5xl font-bold text-purple-600 mb-4">Akinator Clone</h1>
        <p className="text-xl text-gray-600 mb-8">
          Think of a character, and I'll try to guess who it is!
        </p>
        <a
          href="/game"
          className="inline-block px-8 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition"
        >
          Start Game
        </a>
      </div>
    </main>
  )
}
