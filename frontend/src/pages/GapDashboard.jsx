import { useState, useEffect } from 'react'
import { AlertTriangle, RefreshCw, Play, TrendingUp } from 'lucide-react'
import { api } from '../services/api'

export default function GapDashboard() {
  const [gaps, setGaps] = useState([])
  const [stats, setStats] = useState(null)
  const [isLoading, setIsLoading] = useState(false)

  const loadGaps = async () => {
    setIsLoading(true)
    try {
      const response = await api.getGaps()
      setGaps(response.data.gaps || [])
    } catch (error) {
      console.error('Failed to load gaps:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const analyzeGaps = async () => {
    setIsLoading(true)
    try {
      const response = await api.analyzeGaps()
      setGaps(response.data.gaps || [])
      loadStats()
    } catch (error) {
      console.error('Analysis failed:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const loadStats = async () => {
    try {
      const response = await api.getGapStats()
      setStats(response.data)
    } catch (error) {
      console.error('Failed to load stats:', error)
    }
  }

  useEffect(() => {
    loadGaps()
    loadStats()
  }, [])

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'bg-red-500'
      case 'medium': return 'bg-yellow-500'
      case 'low': return 'bg-green-500'
      default: return 'bg-gray-500'
    }
  }

  const getGapTypeIcon = (type) => {
    switch (type) {
      case 'missing_root_cause': return '🔍'
      case 'missing_procedure': return '📋'
      case 'retiring_personnel': return '👤'
      case 'recurring_pattern': return '🔄'
      default: return '❓'
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold text-white flex items-center space-x-2">
          <AlertTriangle className="text-warning" />
          <span>Knowledge Gap Dashboard</span>
        </h2>
        <div className="flex space-x-2">
          <button
            onClick={analyzeGaps}
            disabled={isLoading}
            className="flex items-center space-x-2 px-4 py-2 bg-accent text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
          >
            <Play size={18} />
            <span>Analyze</span>
          </button>
          <button
            onClick={loadGaps}
            disabled={isLoading}
            className="flex items-center space-x-2 px-4 py-2 bg-secondary text-white rounded-md hover:bg-gray-700 disabled:opacity-50"
          >
            <RefreshCw size={18} className={isLoading ? 'animate-spin' : ''} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {stats && (
        <div className="grid grid-cols-4 gap-4 mb-4">
          <div className="bg-secondary rounded-md p-4">
            <div className="text-3xl font-bold text-white">{stats.total_gaps}</div>
            <div className="text-sm text-gray-400">Total Gaps</div>
          </div>
          <div className="bg-secondary rounded-md p-4">
            <div className="text-3xl font-bold text-danger">{stats.by_severity.high}</div>
            <div className="text-sm text-gray-400">High Priority</div>
          </div>
          <div className="bg-secondary rounded-md p-4">
            <div className="text-3xl font-bold text-warning">{stats.by_severity.medium}</div>
            <div className="text-sm text-gray-400">Medium Priority</div>
          </div>
          <div className="bg-secondary rounded-md p-4">
            <div className="text-3xl font-bold text-success">{stats.by_severity.low}</div>
            <div className="text-sm text-gray-400">Low Priority</div>
          </div>
        </div>
      )}

      <div className="flex-1 bg-secondary rounded-md p-4 overflow-y-auto">
        <h3 className="text-lg font-semibold text-white mb-3">Detected Knowledge Gaps</h3>
        {gaps.length === 0 ? (
          <div className="text-center text-gray-400 py-8">
            <p>No gaps detected yet. Click "Analyze" to scan your knowledge base.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {gaps.map((gap, idx) => (
              <div
                key={idx}
                className="p-4 bg-gray-800 rounded-md border-l-4 hover:bg-gray-750 transition-colors"
                style={{ borderColor: getSeverityColor(gap.severity) }}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3">
                    <span className="text-2xl">{getGapTypeIcon(gap.type)}</span>
                    <div>
                      <div className="flex items-center space-x-2 mb-1">
                        <span className="text-sm font-semibold text-white">
                          {gap.type.replace(/_/g, ' ').toUpperCase()}
                        </span>
                        <span className={`text-xs px-2 py-1 rounded ${getSeverityColor(gap.severity)} text-white`}>
                          {gap.severity.toUpperCase()}
                        </span>
                        <span className="text-xs text-accent font-semibold">
                          Priority: {gap.priority_score}
                        </span>
                      </div>
                      <p className="text-gray-300 text-sm">{gap.description}</p>
                      {gap.equipment_tag && (
                        <p className="text-xs text-gray-400 mt-1">Equipment: {gap.equipment_tag}</p>
                      )}
                      {gap.person_name && (
                        <p className="text-xs text-gray-400 mt-1">Person: {gap.person_name}</p>
                      )}
                    </div>
                  </div>
                  <button
                    onClick={() => window.location.href = `/interview?gap=${idx}`}
                    className="px-3 py-1 bg-accent text-white text-sm rounded-md hover:bg-blue-600"
                  >
                    Interview
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
