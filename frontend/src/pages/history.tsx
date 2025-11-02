import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Head from 'next/head'
import { userAPI } from '@/lib/api'

interface HistoryItem {
  id: number
  article_id: number
  progress: number
  liked: boolean
  completed: boolean
  article: {
    id: number
    title: string
    url: string
    topic?: string
  }
}

export default function History() {
  const router = useRouter()
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }
    loadHistory()
  }, [])

  const loadHistory = async () => {
    try {
      setLoading(true)
      const data = await userAPI.getHistory({ limit: 50 })
      setHistory(data)
    } catch (error) {
      console.error('Error loading history:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleToggleLike = async (articleId: number, currentLike: boolean) => {
    try {
      await userAPI.toggleLike(articleId, !currentLike)
      loadHistory()
    } catch (error) {
      console.error('Error toggling like:', error)
    }
  }

  return (
    <>
      <Head>
        <title>Listening History - NewsVoice</title>
      </Head>

      <div className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
        <nav className="bg-white dark:bg-gray-800 shadow-sm">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16 items-center">
              <button onClick={() => router.push('/')} className="text-2xl font-bold text-primary-600 dark:text-primary-400">
                NewsVoice
              </button>
            </div>
          </div>
        </nav>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h2 className="text-3xl font-bold mb-6 text-gray-900 dark:text-white">Listening History</h2>

          {loading ? (
            <div className="text-center py-12">
              <p className="text-gray-600 dark:text-gray-400">Loading history...</p>
            </div>
          ) : history.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-600 dark:text-gray-400">No listening history yet.</p>
            </div>
          ) : (
            <div className="space-y-4">
              {history.map((item) => (
                <div
                  key={item.id}
                  className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
                        {item.article.title}
                      </h3>
                      {item.article.topic && (
                        <span className="inline-block px-2 py-1 text-xs font-semibold text-primary-600 bg-primary-100 dark:bg-primary-900 dark:text-primary-300 rounded mb-2">
                          {item.article.topic}
                        </span>
                      )}
                      <div className="mt-4">
                        <div className="flex items-center gap-2 mb-2">
                          <div className="flex-1 bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                            <div
                              className="bg-primary-600 h-2 rounded-full"
                              style={{ width: `${item.progress * 100}%` }}
                            />
                          </div>
                          <span className="text-sm text-gray-600 dark:text-gray-400">
                            {Math.round(item.progress * 100)}%
                          </span>
                        </div>
                        <div className="flex items-center gap-4 text-sm text-gray-500 dark:text-gray-400">
                          {item.completed && (
                            <span className="text-green-600 dark:text-green-400">✓ Completed</span>
                          )}
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 ml-4">
                      <button
                        onClick={() => handleToggleLike(item.article.id, item.liked)}
                        className={`p-2 rounded-full ${
                          item.liked
                            ? 'text-red-600 bg-red-50 dark:bg-red-900'
                            : 'text-gray-400 hover:text-red-600'
                        }`}
                      >
                        <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
                          <path
                            fillRule="evenodd"
                            d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z"
                            clipRule="evenodd"
                          />
                        </svg>
                      </button>
                      <a
                        href={item.article.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-primary-600 hover:text-primary-700 text-sm"
                      >
                        Read →
                      </a>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </main>
      </div>
    </>
  )
}

