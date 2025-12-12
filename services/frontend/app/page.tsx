import Link from 'next/link';

export default function Home() {
  return (
    <main className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Algotrading Platform
        </h1>
        <p className="text-lg text-gray-600 mb-8">
          Midfreq trading platform for Moscow Exchange futures
        </p>
        <Link
          href="/auth/telegram"
          className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
        >
          Login with Telegram
        </Link>
      </div>
    </main>
  )
}
