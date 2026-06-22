import { useState } from 'react'
import { Send, Upload, FileText, Trash2 } from 'lucide-react'
import { api } from '../services/api'

export default function ChatInterface() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [showUpload, setShowUpload] = useState(false)

  const handleSend = async () => {
    if (!input.trim()) return

    const userMessage = { role: 'user', content: input }
    setMessages([...messages, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const response = await api.query(input)
      const assistantMessage = {
        role: 'assistant',
        content: response.data.answer,
        citations: response.data.citations
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Error: ' + error.message }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return

    try {
      await api.uploadDocument(file)
      alert('Document uploaded successfully!')
      setShowUpload(false)
    } catch (error) {
      alert('Upload failed: ' + error.message)
    }
  }

  const handleIndex = async () => {
    try {
      await api.indexDocuments()
      alert('Documents indexed successfully!')
    } catch (error) {
      alert('Indexing failed: ' + error.message)
    }
  }

  const clearHistory = async () => {
    try {
      await api.getChatHistory()
      setMessages([])
    } catch (error) {
      console.error(error)
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold text-white">Knowledge Copilot</h2>
        <div className="flex space-x-2">
          <button
            onClick={() => setShowUpload(!showUpload)}
            className="flex items-center space-x-2 px-4 py-2 bg-accent text-white rounded-md hover:bg-blue-600"
          >
            <Upload size={18} />
            <span>Upload</span>
          </button>
          <button
            onClick={handleIndex}
            className="flex items-center space-x-2 px-4 py-2 bg-success text-white rounded-md hover:bg-green-600"
          >
            <FileText size={18} />
            <span>Index</span>
          </button>
          <button
            onClick={clearHistory}
            className="flex items-center space-x-2 px-4 py-2 bg-danger text-white rounded-md hover:bg-red-600"
          >
            <Trash2 size={18} />
            <span>Clear</span>
          </button>
        </div>
      </div>

      {showUpload && (
        <div className="mb-4 p-4 bg-secondary rounded-md">
          <input
            type="file"
            onChange={handleFileUpload}
            accept=".pdf,.docx,.xlsx,.txt"
            className="text-white"
          />
        </div>
      )}

      <div className="flex-1 overflow-y-auto bg-secondary rounded-md p-4 mb-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-400 py-8">
            <p>Ask me anything about your industrial knowledge base</p>
            <p className="text-sm mt-2">Upload documents first, then index them to enable search</p>
          </div>
        )}
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`mb-4 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}
          >
            <div
              className={`inline-block max-w-[80%] p-3 rounded-lg ${
                msg.role === 'user'
                  ? 'bg-accent text-white'
                  : 'bg-gray-700 text-white'
              }`}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
              {msg.citations && msg.citations.length > 0 && (
                <div className="mt-2 pt-2 border-t border-gray-600">
                  <p className="text-xs text-gray-300">Sources:</p>
                  {msg.citations.map((cit, i) => (
                    <p key={i} className="text-xs text-gray-400">
                      [{i + 1}] {cit.filename}
                    </p>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="text-center text-gray-400">
            <p>Thinking...</p>
          </div>
        )}
      </div>

      <div className="flex space-x-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Ask a question about your plant..."
          className="flex-1 px-4 py-2 bg-secondary text-white rounded-md border border-gray-600 focus:outline-none focus:border-accent"
          disabled={isLoading}
        />
        <button
          onClick={handleSend}
          disabled={isLoading}
          className="px-6 py-2 bg-accent text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
        >
          <Send size={18} />
        </button>
      </div>
    </div>
  )
}
