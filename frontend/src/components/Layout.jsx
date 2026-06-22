import { Link, useLocation } from 'react-router-dom'
import { MessageSquare, Network, AlertTriangle, Mic } from 'lucide-react'

export default function Layout({ children }) {
  const location = useLocation()

  const navItems = [
    { path: '/chat', label: 'Copilot', icon: MessageSquare },
    { path: '/graph', label: 'Knowledge Graph', icon: Network },
    { path: '/gaps', label: 'Gap Dashboard', icon: AlertTriangle },
    { path: '/interview', label: 'Interview Agent', icon: Mic },
  ]

  return (
    <div className="min-h-screen bg-primary">
      <nav className="bg-secondary border-b border-gray-700">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-white">The Operations Brain</h1>
            </div>
            <div className="flex space-x-4">
              {navItems.map((item) => {
                const Icon = item.icon
                const isActive = location.pathname === item.path
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-accent text-white'
                        : 'text-gray-300 hover:bg-gray-700'
                    }`}
                  >
                    <Icon size={18} />
                    <span>{item.label}</span>
                  </Link>
                )
              })}
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-7xl mx-auto px-4 py-6">{children}</main>
    </div>
  )
}
