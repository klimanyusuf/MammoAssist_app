import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import axios from 'axios'

function Login() {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    
    try {
      console.log('📤 Logging in:', formData)
      
      const response = await axios.post('http://localhost:8000/api/auth/login/', {
        username: formData.username,
        password: formData.password
      }, {
        headers: {
          'Content-Type': 'application/json'
        }
      })
      
      console.log('📥 Response:', response.data)
      
      // Check if response has the expected data
      if (response.data && response.data.access) {
        localStorage.setItem('access_token', response.data.access)
        localStorage.setItem('refresh_token', response.data.refresh)
        localStorage.setItem('user', JSON.stringify(response.data.user))
        console.log('✅ Login successful! Redirecting...')
        
        // Force a full page reload to ensure state is fresh
        window.location.href = '/dashboard'
      } else {
        setError('Unexpected response from server')
      }
      
    } catch (err) {
      console.error('❌ Login error:', err.response?.data || err.message)
      
      if (err.response?.status === 401) {
        setError('Invalid username or password')
      } else if (err.response?.data?.error) {
        setError(err.response.data.error)
      } else if (err.response?.data?.detail) {
        setError(err.response.data.detail)
      } else {
        setError('Login failed. Please try again.')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-container">
      <div className="auth-card">
        <h1>🩺 MammoAssist</h1>
        <p className="subtitle">Welcome back! Please log in to continue.</p>
        
        {error && <div style={{color: '#ff4757', textAlign: 'center', marginBottom: '1rem'}}>{error}</div>}
        
        <form onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Username"
            value={formData.username}
            onChange={(e) => setFormData({...formData, username: e.target.value})}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={formData.password}
            onChange={(e) => setFormData({...formData, password: e.target.value})}
            required
          />
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Logging in...' : 'Log In'}
          </button>
        </form>
        
        <div className="link">
          Don't have an account? <Link to="/register">Register here</Link>
        </div>
      </div>
    </div>
  )
}

export default Login