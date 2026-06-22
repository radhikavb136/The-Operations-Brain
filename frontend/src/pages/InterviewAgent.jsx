import { useState, useEffect } from 'react'
import { Mic, Send, CheckCircle, Clock, User } from 'lucide-react'
import { api } from '../services/api'

export default function InterviewAgent() {
  const [sessions, setSessions] = useState([])
  const [currentSession, setCurrentSession] = useState(null)
  const [expertName, setExpertName] = useState('')
  const [selectedGap, setSelectedGap] = useState(null)
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [confidence, setConfidence] = useState('medium')
  const [isLoading, setIsLoading] = useState(false)

  const loadSessions = async () => {
    try {
      const response = await api.getSessions()
      setSessions(response.data.sessions || [])
    } catch (error) {
      console.error('Failed to load sessions:', error)
    }
  }

  const loadGaps = async () => {
    try {
      const response = await api.getGaps()
      return response.data.gaps || []
    } catch (error) {
      console.error('Failed to load gaps:', error)
      return []
    }
  }

  const startInterview = async () => {
    if (!expertName || !selectedGap) return

    setIsLoading(true)
    try {
      const response = await api.startInterview(expertName, selectedGap)
      setCurrentSession({
        id: response.data.session_id,
        expert_name: expertName,
        gap: selectedGap,
        current_question: response.data.initial_question
      })
      setQuestion(response.data.initial_question)
      loadSessions()
    } catch (error) {
      alert('Failed to start interview: ' + error.message)
    } finally {
      setIsLoading(false)
    }
  }

  const submitAnswer = async () => {
    if (!answer.trim() || !currentSession) return

    setIsLoading(true)
    try {
      const response = await api.submitAnswer(
        currentSession.id,
        question,
        answer,
        confidence
      )
      
      setCurrentSession({
        ...currentSession,
        answers: [...(currentSession.answers || []), answer],
        current_question: response.data.followup_question
      })
      setQuestion(response.data.followup_question)
      setAnswer('')
      loadSessions()
    } catch (error) {
      alert('Failed to submit answer: ' + error.message)
    } finally {
      setIsLoading(false)
    }
  }

  const endSession = async () => {
    if (!currentSession) return

    setIsLoading(true)
    try {
      await api.endSession(currentSession.id)
      setCurrentSession(null)
      setExpertName('')
      setSelectedGap(null)
      setQuestion('')
      setAnswer('')
      loadSessions()
    } catch (error) {
      alert('Failed to end session: ' + error.message)
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    loadSessions()
  }, [])

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold text-white flex items-center space-x-2">
          <Mic className="text-accent" />
          <span>Interview Agent</span>
        </h2>
      </div>

      <div className="flex-1 grid grid-cols-2 gap-4">
        {/* Left Panel - Start Interview */}
        <div className="bg-secondary rounded-md p-4">
          <h3 className="text-lg font-semibold text-white mb-3">Start New Interview</h3>
          
          {!currentSession ? (
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Expert Name</label>
                <input
                  type="text"
                  value={expertName}
                  onChange={(e) => setExpertName(e.target.value)}
                  placeholder="Enter expert name..."
                  className="w-full px-3 py-2 bg-gray-800 text-white rounded-md border border-gray-600 focus:outline-none focus:border-accent"
                />
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-1">Select Knowledge Gap</label>
                <select
                  value={selectedGap ? JSON.stringify(selectedGap) : ''}
                  onChange={(e) => setSelectedGap(JSON.parse(e.target.value))}
                  className="w-full px-3 py-2 bg-gray-800 text-white rounded-md border border-gray-600 focus:outline-none focus:border-accent"
                >
                  <option value="">Loading gaps...</option>
                </select>
              </div>

              <button
                onClick={startInterview}
                disabled={!expertName || !selectedGap || isLoading}
                className="w-full px-4 py-2 bg-accent text-white rounded-md hover:bg-blue-600 disabled:opacity-50"
              >
                Start Interview
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="p-3 bg-gray-800 rounded-md">
                <div className="flex items-center space-x-2 mb-2">
                  <User size={18} className="text-accent" />
                  <span className="text-white font-semibold">{currentSession.expert_name}</span>
                </div>
                <div className="text-sm text-gray-400">
                  Gap: {currentSession.gap.type.replace(/_/g, ' ')}
                </div>
              </div>

              <button
                onClick={endSession}
                disabled={isLoading}
                className="w-full px-4 py-2 bg-danger text-white rounded-md hover:bg-red-600 disabled:opacity-50"
              >
                End Session
              </button>
            </div>
          )}
        </div>

        {/* Right Panel - Current Interview */}
        <div className="bg-secondary rounded-md p-4">
          <h3 className="text-lg font-semibold text-white mb-3">Current Interview</h3>
          
          {currentSession ? (
            <div className="space-y-4">
              <div className="p-3 bg-gray-800 rounded-md">
                <div className="text-sm text-gray-400 mb-1">Question:</div>
                <p className="text-white">{question}</p>
              </div>

              <div>
                <textarea
                  value={answer}
                  onChange={(e) => setAnswer(e.target.value)}
                  placeholder="Type your answer here..."
                  className="w-full h-32 px-3 py-2 bg-gray-800 text-white rounded-md border border-gray-600 focus:outline-none focus:border-accent resize-none"
                />
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-1">Confidence Level</label>
                <select
                  value={confidence}
                  onChange={(e) => setConfidence(e.target.value)}
                  className="w-full px-3 py-2 bg-gray-800 text-white rounded-md border border-gray-600 focus:outline-none focus:border-accent"
                >
                  <option value="high">High - Verified record</option>
                  <option value="medium">Medium - Confident memory</option>
                  <option value="low">Low - Best recollection</option>
                </select>
              </div>

              <button
                onClick={submitAnswer}
                disabled={!answer.trim() || isLoading}
                className="w-full px-4 py-2 bg-success text-white rounded-md hover:bg-green-600 disabled:opacity-50"
              >
                <Send size={18} className="inline mr-2" />
                Submit Answer
              </button>

              {currentSession.answers && currentSession.answers.length > 0 && (
                <div className="p-3 bg-gray-800 rounded-md">
                  <div className="text-sm text-gray-400 mb-2">Answers Given: {currentSession.answers.length}</div>
                  <div className="text-xs text-success flex items-center">
                    <CheckCircle size={14} className="mr-1" />
                    Knowledge captured
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="text-center text-gray-400 py-8">
              <p>No active interview session</p>
              <p className="text-sm mt-2">Start an interview to capture expert knowledge</p>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Panel - Session History */}
      <div className="mt-4 bg-secondary rounded-md p-4">
        <h3 className="text-lg font-semibold text-white mb-3">Interview Sessions</h3>
        {sessions.length === 0 ? (
          <div className="text-center text-gray-400 py-4">
            <p>No interview sessions yet</p>
          </div>
        ) : (
          <div className="space-y-2 max-h-32 overflow-y-auto">
            {sessions.map((session, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between p-2 bg-gray-800 rounded-md"
              >
                <div className="flex items-center space-x-3">
                  {session.status === 'completed' ? (
                    <CheckCircle size={16} className="text-success" />
                  ) : (
                    <Clock size={16} className="text-warning" />
                  )}
                  <span className="text-white text-sm">{session.expert_name}</span>
                  <span className="text-xs text-gray-400">
                    {session.answers_received?.length || 0} answers
                  </span>
                </div>
                <span className="text-xs text-gray-500">{session.started_at?.split('T')[0]}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
