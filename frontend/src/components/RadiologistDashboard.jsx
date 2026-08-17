import React, { useState } from 'react'
import { screenings } from '../services/api'
import LLMChat from './LLMChat'

function RadiologistDashboard({ user }) {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [heatmap, setHeatmap] = useState(null)
  const [screeningResult, setScreeningResult] = useState(null)

  const handleFileChange = (e) => {
    setFile(e.target.files[0])
    setResult(null)
    setError('')
    setHeatmap(null)
    setScreeningResult(null)
  }

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first.')
      return
    }

    setLoading(true)
    setError('')
    
    try {
      const response = await screenings.analyze(file)
      setResult(response.data)
      setScreeningResult(response.data)
      
      if (response.data.heatmap) {
        setHeatmap(`data:image/png;base64,${response.data.heatmap}`)
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Analysis failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      {/* Stats Cards */}
      <div className="dashboard-grid">
        <div className="stat-card">
          <div className="number">0</div>
          <div className="label">Pending Reviews</div>
        </div>
        <div className="stat-card">
          <div className="number">0</div>
          <div className="label">Reviewed Today</div>
        </div>
        <div className="stat-card">
          <div className="number">0</div>
          <div className="label">Total Reviews</div>
        </div>
      </div>

      {/* Upload Section */}
      <div className="upload-section">
        <h2>📤 Upload Mammogram for Clinical Review</h2>
        <div style={{ marginBottom: '1rem' }}>
          <input 
            type="file" 
            accept=".dcm" 
            onChange={handleFileChange}
            style={{ padding: '0.5rem' }}
          />
          {file && (
            <span style={{ marginLeft: '1rem', color: '#666' }}>
              Selected: {file.name}
            </span>
          )}
        </div>
        <button 
          onClick={handleUpload} 
          disabled={loading || !file}
          className="btn-primary"
          style={{
            padding: '0.75rem 2rem',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            border: 'none',
            borderRadius: '12px',
            fontWeight: '600',
            cursor: loading ? 'not-allowed' : 'pointer',
            transition: 'transform 0.2s ease',
            opacity: loading ? 0.7 : 1
          }}
        >
          {loading ? 'Analyzing...' : '🔬 Analyze'}
        </button>
        
        {error && (
          <div style={{ color: '#ff4757', marginTop: '1rem', padding: '0.75rem', background: '#fff0f0', borderRadius: '8px' }}>
            ❌ {error}
          </div>
        )}
        
        {result && (
          <div style={{ marginTop: '1.5rem' }}>
            {/* Clinical Report */}
            <div style={{ 
              background: '#f8f9ff', 
              borderRadius: '16px', 
              padding: '1.5rem',
              border: '2px solid #667eea'
            }}>
              <h3 style={{ marginTop: 0, color: '#667eea' }}>🔬 Clinical Report</h3>
              
              <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '1rem' }}>
                <tbody>
                  <tr style={{ borderBottom: '1px solid #e0e0e0' }}>
                    <td style={{ padding: '0.5rem', fontWeight: '600' }}>AI Assessment</td>
                    <td style={{ padding: '0.5rem' }}>{result.finding}</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #e0e0e0' }}>
                    <td style={{ padding: '0.5rem', fontWeight: '600' }}>Confidence</td>
                    <td style={{ padding: '0.5rem' }}>{(result.confidence * 100).toFixed(1)}%</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #e0e0e0' }}>
                    <td style={{ padding: '0.5rem', fontWeight: '600' }}>BI-RADS</td>
                    <td style={{ padding: '0.5rem' }}>{result.birads_category}</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #e0e0e0' }}>
                    <td style={{ padding: '0.5rem', fontWeight: '600' }}>Requires Review</td>
                    <td style={{ padding: '0.5rem', color: result.requires_review ? '#ff4757' : '#28a745' }}>
                      {result.requires_review ? '⚠️ Yes' : '✅ No'}
                    </td>
                  </tr>
                  <tr>
                    <td style={{ padding: '0.5rem', fontWeight: '600' }}>Probabilities</td>
                    <td style={{ padding: '0.5rem' }}>
                      Benign: {(result.probabilities?.benign * 100).toFixed(1)}%<br />
                      Malignant: {(result.probabilities?.malignant * 100).toFixed(1)}%
                    </td>
                  </tr>
                </tbody>
              </table>
              
              <div style={{ 
                marginTop: '1rem', 
                padding: '1rem', 
                background: 'white', 
                borderRadius: '8px',
                borderLeft: '4px solid #667eea'
              }}>
                <p><strong>AI Notes:</strong></p>
                <p style={{ whiteSpace: 'pre-wrap' }}>{result.explanation || 'No additional notes.'}</p>
              </div>
              
              <div style={{ marginTop: '1rem' }}>
                <p><strong>Recommendations:</strong></p>
                <ul style={{ margin: '0.5rem 0', paddingLeft: '1.5rem' }}>
                  <li>🔴 {result.requires_review ? 'Immediate review required' : 'Routine review'}</li>
                  <li>📋 Clinical correlation with patient history recommended</li>
                  <li>🔄 Consider additional imaging if clinically indicated</li>
                </ul>
              </div>
            </div>
            
            {heatmap && (
              <div style={{ marginTop: '1rem' }}>
                <h4>🧠 AI Attention Heatmap (Grad-CAM)</h4>
                <img 
                  src={heatmap} 
                  alt="Grad-CAM Heatmap" 
                  style={{ maxWidth: '100%', borderRadius: '12px', border: '1px solid #e0e0e0' }}
                />
                <p style={{ color: '#666', fontSize: '0.9rem', marginTop: '0.5rem' }}>
                  🔥 Red areas indicate where the AI focused to make its decision
                </p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* LLM Chat */}
      <LLMChat user={user} screeningResult={screeningResult} />
    </div>
  )
}

export default RadiologistDashboard