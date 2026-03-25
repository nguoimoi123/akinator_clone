import './globals.css'

export const metadata = {
  title: 'Akinator Clone',
  description: 'Nghĩ đến một nhân vật và tôi sẽ đoán ngay!',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body style={{ margin: 0, padding: 0, background: '#0f0c29', minHeight: '100vh' }}>
        {children}
      </body>
    </html>
  )
}
