import { Article } from '@/lib/api'

interface ArticleCardProps {
  article: Article
  onClick: () => void
}

export default function ArticleCard({ article, onClick }: ArticleCardProps) {
  const formatDate = (dateString?: string) => {
    if (!dateString) return ''
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  }

  return (
    <div
      onClick={onClick}
      className="bg-white dark:bg-gray-800 rounded-lg shadow-md hover:shadow-lg transition-shadow cursor-pointer overflow-hidden"
    >
      <div className="p-6">
        <div className="flex items-center justify-between mb-2">
          {article.topic && (
            <span className="px-2 py-1 text-xs font-semibold text-primary-600 bg-primary-100 dark:bg-primary-900 dark:text-primary-300 rounded">
              {article.topic}
            </span>
          )}
          <span className="text-xs text-gray-500 dark:text-gray-400">
            {formatDate(article.published_at)}
          </span>
        </div>
        
        <h3 className="text-xl font-bold mb-3 text-gray-900 dark:text-white line-clamp-2">
          {article.title}
        </h3>
        
        {article.summary && (
          <p className="text-gray-600 dark:text-gray-300 text-sm line-clamp-3 mb-4">
            {article.summary}
          </p>
        )}
        
        <div className="flex items-center justify-between">
          <button className="text-primary-600 dark:text-primary-400 hover:text-primary-700 font-medium text-sm flex items-center gap-2">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.086v4.828a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Listen
          </button>
          
          <a
            href={article.url}
            target="_blank"
            rel="noopener noreferrer"
            onClick={(e) => e.stopPropagation()}
            className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 text-sm"
          >
            Read →
          </a>
        </div>
      </div>
    </div>
  )
}

