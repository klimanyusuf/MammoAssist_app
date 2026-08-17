import React, { useState } from 'react'
import { screenings } from '../services/api'
import LLMChat from './LLMChat'

function PatientDashboard({ user }) {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [heatmap, setHeatmap] = useState(null)
  const [screeningResult, setScreeningResult] = useState(null)

  // Markdown to HTML renderer
  const renderMarkdown = (text) => {
    if (!text) return '';
    
    let html = text;
    
    // Convert headers (## Title)
    html = html.replace(/## (.*?)\n/g, '<h4 style="margin: 0.75rem 0 0.25rem 0; color: #333;">$1</h4>');
    
    // Convert bold (**text**)
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Convert italic (*text*)
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');
    
    // Convert numbered lists (1., 2., 3.)
    html = html.replace(/(\d+)\. (.*?)\n/g, '<div style="display: flex; gap: 8px; margin: 4px 0;"><span style="font-weight: 600; color: #667eea;">$1.</span><span>$2</span></div>');
    
    // Convert bullet lists (- item)
    html = html.replace(/- (.*?)\n/g, '<div style="display: flex; gap: 8px; margin: 4px 0;"><span style="color: #667eea;">•</span><span>$1</span></div>');
    
    // Convert horizontal rules (---)
    html = html.replace(/---/g, '<hr style="margin: 12px 0; border: none; border-top: 1px solid #e0e0e0;" />');
    
    // Convert line breaks
    html = html.replace(/\n/g, '<br />');
    
    return html;
  };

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
          <div className="number">{user?.screenings?.length || 0}</div>
          <div className="label">Total Screenings</div>
        </div>
        <div className="stat-card">
          <div className="number">0</div>
          <div className="label">Pending Results</div>
        </div>
        <div className="stat-card">
          <div className="number">0</div>
          <div className="label">Completed</div>
        </div>
      </div>

      {/* Upload Section */}
      <div className="upload-section">
        <h2>📤 Upload Mammogram for Analysis</h2>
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
            <div style={{ 
              background: '#f8f9ff', 
              borderRadius: '16px', 
              padding: '1.5rem',
              border: result.finding === 'Malignant' ? '2px solid #ff4757' : '2px solid #28a745'
            }}>
              <h3 style={{ marginTop: 0, color: result.finding === 'Malignant' ? '#ff4757' : '#28a745' }}>
                {result.finding === 'Malignant' ? '⚠️ ' : '✅ '}
                {result.finding}
              </h3>
              <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(1)}%</p>
              <p><strong>BI-RADS:</strong> {result.birads_category}</p>
              <p><strong>Requires Review:</strong> {result.requires_review ? '⚠️ Yes' : '✅ No'}</p>
              <p><strong>Benign:</strong> {(result.probabilities?.benign * 100).toFixed(1)}%</p>
              <p><strong>Malignant:</strong> {(result.probabilities?.malignant * 100).toFixed(1)}%</p>
              
              {/* Render patient message as Markdown */}
              <div style={{ 
                marginTop: '1rem', 
                padding: '1rem', 
                background: 'white', 
                borderRadius: '8px',
                borderLeft: '4px solid #667eea'
              }}>
                <div 
                  dangerouslySetInnerHTML={{ 
                    __html: renderMarkdown(result.patient_message) 
                  }} 
                />
              </div>
            </div>
            
            {heatmap && (
              <div style={{ marginTop: '1rem' }}>
                <h4>🧠 AI Attention Heatmap</h4>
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

export default PatientDashboard