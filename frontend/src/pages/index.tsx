import { useState, useEffect } from 'react'
import Head from 'next/head'
import { useRouter } from 'next/router'
import { articlesAPI, audioAPI, userAPI } from '@/lib/api'
import { Article, AudioFile } from '@/lib/api'
import AudioPlayer from '@/components/AudioPlayer'
import ArticleCard from '@/components/ArticleCard'

export default function Home() {
  const router = useRouter()
  const [articles, setArticles] = useState<Article[]>([])
  const [loading, setLoading] = useState(true)
  const [currentArticle, setCurrentArticle] = useState<Article | null>(null)
  const [currentAudio, setCurrentAudio] = useState<AudioFile | null>(null)

  useEffect(() => {
    // Check if user is logged in
    const token = localStorage.getItem('access_token')
    if (!token) {
      router.push('/login')
      return
    }

    loadFeed()
  }, [])

  const loadFeed = async () => {
    try {
      setLoading(true)
      const data = await articlesAPI.getFeed({ limit: 20 })
      setArticles(data)
    } catch (error) {
      console.error('Error loading feed:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleArticleClick = async (article: Article) => {
    setCurrentArticle(article)
    try {
      let audio = await audioAPI.getArticleAudio(article.id)
      if (!audio) {
        // Generate audio if it doesn't exist
        await audioAPI.generateAudio(article.id, 'alloy', true)
        // Poll for audio generation
        setTimeout(async () => {
          audio = await audioAPI.getArticleAudio(article.id)
          if (audio) setCurrentAudio(audio)
        }, 5000)
      } else {
        setCurrentAudio(audio)
      }
    } catch (error) {
      console.error('Error loading audio:', error)
    }
  }

  return (
    <>
      <Head>
        <title>NewsVoice - Your Audio News Feed</title>
        <meta name="description" content="Listen to your favorite news articles" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <div className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
        <nav className="bg-white dark:bg-gray-800 shadow-sm">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16 items-center">
              <h1 className="text-2xl font-bold text-primary-600 dark:text-primary-400">
                NewsVoice
              </h1>
              <div className="flex gap-4">
                <button
                  onClick={() => router.push('/sources')}
                  className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 hover:text-primary-600"
                >
                  Sources
                </button>
                <button
                  onClick={() => router.push('/history')}
                  className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 hover:text-primary-600"
                >
                  History
                </button>
                <button
                  onClick={() => {
                    localStorage.removeItem('access_token')
                    router.push('/login')
                  }}
                  className="px-4 py-2 text-sm font-medium text-red-600 hover:text-red-700"
                >
                  Logout
                </button>
              </div>
            </div>
          </div>
        </nav>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h2 className="text-3xl font-bold mb-6 text-gray-900 dark:text-white">
            Your News Feed
          </h2>

          {loading ? (
            <div className="text-center py-12">
              <p className="text-gray-600 dark:text-gray-400">Loading articles...</p>
            </div>
          ) : articles.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-600 dark:text-gray-400">No articles found. Check your sources!</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {articles.map((article) => (
                <ArticleCard
                  key={article.id}
                  article={article}
                  onClick={() => handleArticleClick(article)}
                />
              ))}
            </div>
          )}
        </main>

        {currentArticle && currentAudio && (
          <AudioPlayer
            article={currentArticle}
            audio={currentAudio}
            onClose={() => {
              setCurrentArticle(null)
              setCurrentAudio(null)
            }}
          />
        )}
      </div>
    </>
  )
}

