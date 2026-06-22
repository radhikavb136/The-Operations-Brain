import { useState, useEffect } from 'react'
import { Search, RefreshCw } from 'lucide-react'
import { api } from '../services/api'

export default function GraphVisualization() {
  const [nodes, setNodes] = useState([])
  const [relationships, setRelationships] = useState([])
  const [searchTerm, setSearchTerm] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const loadData = async () => {
    setIsLoading(true)
    try {
      const [nodesRes, relsRes] = await Promise.all([
        api.getNodes(),
        api.getRelationships()
      ])
      setNodes(nodesRes.data.nodes || [])
      setRelationships(relsRes.data.relationships || [])
    } catch (error) {
      console.error('Failed to load graph:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSearch = async () => {
    if (!searchTerm.trim()) return
    setIsLoading(true)
    try {
      const response = await api.searchGraph(searchTerm)
      setNodes(response.data.results || [])
    } catch (error) {
      console.error('Search failed:', error)
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const getNodeColor = (labels) => {
    if (labels.includes('Equipment')) return '#3b82f6'
    if (labels.includes('Document')) return '#10b981'
    if (labels.includes('Person')) return '#f59e0b'
    if (labels.includes('FailureEvent')) return '#ef4444'
    if (labels.includes('Interview')) return '#8b5cf6'
    return '#6b7280'
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold text-white">Knowledge Graph</h2>
        <button
          onClick={loadData}
          disabled={isLoading}
          className="flex items-center space-x-2 px-4 py-2 bg-accent text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
        >
          <RefreshCw size={18} className={isLoading ? 'animate-spin' : ''} />
          <span>Refresh</span>
        </button>
      </div>

      <div className="flex space-x-2 mb-4">
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
          placeholder="Search the knowledge graph..."
          className="flex-1 px-4 py-2 bg-secondary text-white rounded-md border border-gray-600 focus:outline-none focus:border-accent"
        />
        <button
          onClick={handleSearch}
          disabled={isLoading}
          className="px-6 py-2 bg-accent text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
        >
          <Search size={18} />
        </button>
      </div>

      <div className="flex-1 grid grid-cols-2 gap-4 overflow-y-auto">
        <div className="bg-secondary rounded-md p-4">
          <h3 className="text-lg font-semibold text-white mb-3">Nodes ({nodes.length})</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {nodes.map((node, idx) => (
              <div
                key={idx}
                className="p-3 bg-gray-800 rounded-md border-l-4"
                style={{ borderColor: getNodeColor(node.labels) }}
              >
                <div className="flex items-center space-x-2 mb-1">
                  <span className="text-xs px-2 py-1 bg-gray-700 rounded text-gray-300">
                    {node.labels[0]}
                  </span>
                </div>
                <pre className="text-xs text-gray-300 overflow-x-auto">
                  {JSON.stringify(node.properties, null, 2)}
                </pre>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-secondary rounded-md p-4">
          <h3 className="text-lg font-semibold text-white mb-3">
            Relationships ({relationships.length})
          </h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {relationships.map((rel, idx) => (
              <div key={idx} className="p-3 bg-gray-800 rounded-md">
                <div className="text-sm text-accent font-semibold mb-1">{rel.type}</div>
                <div className="text-xs text-gray-400">
                  {rel.from.tag || rel.from.name || rel.from.id} → {rel.to.tag || rel.to.name || rel.to.id}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-4 flex space-x-4 text-sm text-gray-400">
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-blue-500 rounded"></div>
          <span>Equipment</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-green-500 rounded"></div>
          <span>Document</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-yellow-500 rounded"></div>
          <span>Person</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-red-500 rounded"></div>
          <span>Failure Event</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-purple-500 rounded"></div>
          <span>Interview</span>
        </div>
      </div>
    </div>
  )
}
