import axios from 'axios'

const API_BASE = '/api'

export const api = {
  // Document Upload
  uploadDocument: async (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return axios.post(`${API_BASE}/documents/upload`, formData)
  },
  getDocuments: async () => {
    return axios.get(`${API_BASE}/documents`)
  },

  // Chat/RAG
  query: async (query, useRag = true) => {
    return axios.post(`${API_BASE}/chat/query`, { query, use_rag: useRag })
  },
  getChatHistory: async () => {
    return axios.get(`${API_BASE}/chat/history`)
  },
  indexDocuments: async () => {
    return axios.post(`${API_BASE}/chat/index`)
  },

  // Knowledge Graph
  getNodes: async () => {
    return axios.get(`${API_BASE}/graph/nodes`)
  },
  getRelationships: async () => {
    return axios.get(`${API_BASE}/graph/relationships`)
  },
  searchGraph: async (searchTerm) => {
    return axios.get(`${API_BASE}/graph/search/${searchTerm}`)
  },

  // Gap Detection
  getGaps: async () => {
    return axios.get(`${API_BASE}/gaps`)
  },
  analyzeGaps: async () => {
    return axios.post(`${API_BASE}/gaps/analyze`)
  },
  getTopGaps: async (limit = 10) => {
    return axios.get(`${API_BASE}/gaps/top?limit=${limit}`)
  },
  getGapStats: async () => {
    return axios.get(`${API_BASE}/gaps/stats`)
  },

  // Interview Agent
  startInterview: async (expertName, gap) => {
    return axios.post(`${API_BASE}/interview/start`, {
      expert_name: expertName,
      gap
    })
  },
  submitAnswer: async (sessionId, question, answer, confidence) => {
    return axios.post(`${API_BASE}/interview/answer`, {
      session_id: sessionId,
      question,
      answer,
      confidence
    })
  },
  getSession: async (sessionId) => {
    return axios.get(`${API_BASE}/interview/session/${sessionId}`)
  },
  endSession: async (sessionId) => {
    return axios.post(`${API_BASE}/interview/session/${sessionId}/end`)
  },
  getSessions: async () => {
    return axios.get(`${API_BASE}/interview/sessions`)
  }
}
