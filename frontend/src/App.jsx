import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import ChatInterface from './pages/ChatInterface'
import GraphVisualization from './pages/GraphVisualization'
import GapDashboard from './pages/GapDashboard'
import InterviewAgent from './pages/InterviewAgent'

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/chat" replace />} />
          <Route path="/chat" element={<ChatInterface />} />
          <Route path="/graph" element={<GraphVisualization />} />
          <Route path="/gaps" element={<GapDashboard />} />
          <Route path="/interview" element={<InterviewAgent />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App
