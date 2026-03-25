export const metadata = {
  title: "Akinator Clone",
  description: "A 20 questions style guessing game powered by Wikidata",
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="bg-gradient-to-b from-purple-50 to-blue-50">
        {children}
      </body>
    </html>
  )
}
