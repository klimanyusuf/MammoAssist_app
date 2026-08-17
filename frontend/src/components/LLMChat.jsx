import React, { useState, useRef, useEffect } from 'react'
import axios from 'axios'

function LLMChat({ user, screeningResult = null }) {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages])

  // Initial greeting when chat opens
  useEffect(() => {
    if (isOpen && messages.length === 0) {
      const role = user?.role || 'patient'
      const greeting = role === 'patient' 
        ? "👋 Hello! I'm your MammoAssist AI assistant. I can help you understand your screening results and answer questions about mammograms. How can I help you today?"
        : "👋 Hello! I'm your MammoAssist AI assistant for radiologists. I can provide clinical insights and help with case review. How can I assist you?"
      
      setMessages([
        { role: 'assistant', content: greeting, timestamp: new Date().toISOString() }
      ])
    }
  }, [isOpen])

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return
    
    // Add user message to chat
    const userMessage = { 
      role: 'user', 
      content: inputMessage, 
      timestamp: new Date().toISOString() 
    }
    setMessages(prev => [...prev, userMessage])
    setInputMessage('')
    setIsLoading(true)

    try {
      const token = localStorage.getItem('access_token')
      const response = await axios.post('http://localhost:8000/api/chat/', 
        {
          message: inputMessage,
          context: { screening_result: screeningResult }
        },
        {
          headers: { 'Authorization': `Bearer ${token}` }
        }
      )

      const assistantMessage = {
        role: 'assistant',
        content: response.data.response || 'I received your message but I\'m having trouble responding. Please try again.',
        timestamp: new Date().toISOString()
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('Chat error:', error)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: '⚠️ Sorry, I\'m having trouble connecting. Please try again later.',
        timestamp: new Date().toISOString()
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  return (
    <>
      {/* Floating Chat Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        style={{
          position: 'fixed',
          bottom: '24px',
          right: '24px',
          width: '64px',
          height: '64px',
          borderRadius: '50%',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          border: 'none',
          fontSize: '28px',
          cursor: 'pointer',
          boxShadow: '0 4px 20px rgba(102, 126, 234, 0.4)',
          zIndex: 1000,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          transition: 'transform 0.2s ease, box-shadow 0.2s ease',
        }}
        onMouseEnter={(e) => {
          e.target.style.transform = 'scale(1.1)'
          e.target.style.boxShadow = '0 8px 30px rgba(102, 126, 234, 0.5)'
        }}
        onMouseLeave={(e) => {
          e.target.style.transform = 'scale(1)'
          e.target.style.boxShadow = '0 4px 20px rgba(102, 126, 234, 0.4)'
        }}
      >
        💬
      </button>

      {/* Chat Modal */}
      {isOpen && (
        <div style={{
          position: 'fixed',
          bottom: '100px',
          right: '24px',
          width: '400px',
          maxHeight: '500px',
          background: 'white',
          borderRadius: '16px',
          boxShadow: '0 10px 50px rgba(0,0,0,0.2)',
          zIndex: 1000,
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          border: '1px solid #e0e0e0',
        }}>
          {/* Chat Header */}
          <div style={{
            padding: '16px 20px',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}>
            <div>
              <span style={{ fontSize: '18px', fontWeight: '600' }}>🤖 AI Assistant</span>
              <div style={{ fontSize: '12px', opacity: 0.8 }}>Powered by MammoAssist</div>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'white',
                fontSize: '20px',
                cursor: 'pointer',
              }}
            >
              ✕
            </button>
          </div>

          {/* Chat Messages */}
          <div style={{
            flex: 1,
            padding: '16px',
            overflowY: 'auto',
            minHeight: '300px',
            maxHeight: '350px',
          }}>
            {messages.map((msg, index) => (
              <div
                key={index}
                style={{
                  marginBottom: '12px',
                  display: 'flex',
                  justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                }}
              >
                <div
                  style={{
                    maxWidth: '80%',
                    padding: '10px 14px',
                    borderRadius: '12px',
                    background: msg.role === 'user' ? '#667eea' : '#f0f0f0',
                    color: msg.role === 'user' ? 'white' : '#333',
                    fontSize: '14px',
                    wordWrap: 'break-word',
                  }}
                >
                  {msg.content}
                  <div style={{
                    fontSize: '10px',
                    opacity: 0.6,
                    marginTop: '4px',
                    color: msg.role === 'user' ? 'rgba(255,255,255,0.7)' : '#666',
                  }}>
                    {new Date(msg.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              </div>
            ))}
            {isLoading && (
              <div style={{
                display: 'flex',
                justifyContent: 'flex-start',
                marginBottom: '12px',
              }}>
                <div style={{
                  background: '#f0f0f0',
                  padding: '10px 14px',
                  borderRadius: '12px',
                  color: '#666',
                }}>
                  Thinking...
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Chat Input */}
          <div style={{
            padding: '12px 16px',
            borderTop: '1px solid #e0e0e0',
            display: 'flex',
            gap: '8px',
            background: '#fafafa',
          }}>
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask me anything..."
              style={{
                flex: 1,
                padding: '8px 12px',
                border: '2px solid #e0e0e0',
                borderRadius: '8px',
                fontSize: '14px',
                outline: 'none',
                transition: 'border-color 0.2s ease',
              }}
              onFocus={(e) => e.target.style.borderColor = '#667eea'}
              onBlur={(e) => e.target.style.borderColor = '#e0e0e0'}
            />
            <button
              onClick={handleSendMessage}
              disabled={isLoading}
              style={{
                padding: '8px 16px',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                fontWeight: '600',
                fontSize: '14px',
                transition: 'transform 0.2s ease',
                opacity: isLoading ? 0.6 : 1,
              }}
              onMouseEnter={(e) => e.target.style.transform = 'scale(1.02)'}
              onMouseLeave={(e) => e.target.style.transform = 'scale(1)'}
            >
              Send
            </button>
          </div>
        </div>
      )}
    </>
  )
}

export default LLMChat