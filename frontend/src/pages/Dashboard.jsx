import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import PatientDashboard from '../components/PatientDashboard'
import RadiologistDashboard from '../components/RadiologistDashboard'

function Dashboard() {
  const navigate = useNavigate()
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const userData = localStorage.getItem('user')
    const token = localStorage.getItem('access_token')
    
    console.log('📊 Dashboard loading...', { userData, token })
    
    if (!token || !userData) {
      console.log('❌ No token or user data, redirecting to login')
      navigate('/login')
      return
    }
    
    try {
      const parsedUser = JSON.parse(userData)
      setUser(parsedUser)
      console.log('✅ User loaded:', parsedUser)
    } catch (e) {
      console.error('❌ Error parsing user data:', e)
      localStorage.clear()
      navigate('/login')
    } finally {
      setLoading(false)
    }
  }, [navigate])

  const handleLogout = () => {
    console.log('🚪 Logging out...')
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    window.location.href = '/login'
  }

  if (loading) {
    return <div style={{textAlign: 'center', padding: '2rem'}}>Loading...</div>
  }

  if (!user) {
    return null
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>🩺 MammoAssist</h1>
        <div className="user-info">
          <span>Welcome, {user.first_name || user.username}</span>
          <button className="logout-btn" onClick={handleLogout}>Logout</button>
        </div>
      </div>
      
      {user.role === 'patient' ? (
        <PatientDashboard user={user} />
      ) : (
        <RadiologistDashboard user={user} />
      )}
    </div>
  )
}

export default Dashboard