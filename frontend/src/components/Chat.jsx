import React, { useState } from 'react'
import { chat } from '../api'

export default function Chat({ docId }) {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const clearChat = () => {
    setMessages([])
    setQuestion('')
  }

  const ask = async (e) => {
    e.preventDefault()
    if (!docId) {
      setMessages([...messages, { 
        type: 'assistant', 
        content: 'Please upload a document first.' 
      }])
      return
    }
    if (!question.trim()) return
    
    const userMessage = { type: 'user', content: question }
    setMessages([...messages, userMessage])
    setLoading(true)
    
    try {
      // Include the formatting requirement in the question
      const formattedQuestion = question.toLowerCase().includes('point') || 
                               question.toLowerCase().includes('list') || 
                               question.toLowerCase().includes('bullet') ?
                               `Please provide a point-wise response for: ${question}` : question;
      
      const resp = await chat(docId, formattedQuestion)
      let formattedAnswer = resp.answer
      
      // Clean up the response
      formattedAnswer = formattedAnswer
        // Remove chunk IDs
        .replace(/Used chunks:.*$/m, '')
        // Remove question repetition
        .replace(/Question:.*?\n/g, '')
        // Remove "Provide concise answer..." lines
        .replace(/Provide concise answer.*?\n/g, '')
        // Clean up any "---" separators
        .replace(/---+/g, '')
        // Remove "Answer the question:" and "Answer:" prefixes
        .replace(/^Answer the question:\s*/gm, '')
        .replace(/^Answer:\s*/gm, '')
        // Remove repetitive point-wise response requests
        .replace(/Please provide a point-wise response for:.*$/gm, '')
        // Remove any trailing system messages
        .replace(/\n+\s*(\[.*?\]|\(.*?\))?\s*$/g, '')
        // Clean up multiple blank lines
        .replace(/\n{3,}/g, '\n\n')
        .trim()
      
      // Format the response if it's not already in points format
      if (formattedQuestion.includes('point-wise')) {
        if (!formattedAnswer.includes('\n-') && !formattedAnswer.includes('\n•') && !formattedAnswer.includes('\n1.')) {
          // Split on sentences but preserve structural integrity
          const points = formattedAnswer
            .split(/(?<=\.|\?|\!)\s+/)
            .filter(point => point.trim().length > 0)
            .map(point => point.trim())
            
          // Combine short phrases and split long ones
          const formattedPoints = []
          let currentPoint = ''
          
          points.forEach(point => {
            if (currentPoint.length === 0) {
              currentPoint = point
            } else if (currentPoint.length + point.length < 100) {
              currentPoint += ' ' + point
            } else {
              formattedPoints.push(currentPoint)
              currentPoint = point
            }
          })
          if (currentPoint.length > 0) {
            formattedPoints.push(currentPoint)
          }
          
          // Format as numbered points
          formattedAnswer = formattedPoints
            .map((point, index) => `${index + 1}. ${point}`)
            .join('\n')
        }
      }
      
      setMessages(msgs => [...msgs, { 
        type: 'assistant', 
        content: formattedAnswer 
      }])
    } catch (err) {
      console.error(err)
      setMessages(msgs => [...msgs, { 
        type: 'assistant', 
        content: 'Error contacting the server.' 
      }])
    } finally {
      setLoading(false)
      setQuestion('')
    }
  }

  return (
    <div>
      <div className="chat-header">
        <h2>Chat with Document</h2>
        {messages.length > 0 && (
          <button 
            className="clear-all-button" 
            onClick={clearChat}
            title="Clear entire chat history"
          >
            Clear All
          </button>
        )}
      </div>
      <div className="chat-messages">
        {messages.map((message, index) => (
          <div key={index} className={`message ${message.type}`}>
            {message.type === 'assistant' && message.content.includes('\n') ? (
              <pre className="points-format">{message.content}</pre>
            ) : (
              message.content
            )}
          </div>
        ))}
        {loading && (
          <div className="message assistant loading">
            <div className="loading-spinner" />
          </div>
        )}
      </div>

      <form onSubmit={ask} className="chat-form">
        <textarea 
          value={question} 
          onChange={(e) => setQuestion(e.target.value)} 
          placeholder="Ask something about the uploaded document..." 
          disabled={loading}
        />
        <div className="chat-controls">
          <button className="clear-all" type="button" onClick={clearChat}>
            Clear Chat
          </button>
          <button type="submit" disabled={loading || !question.trim()}>
            Ask
          </button>
        </div>
      </form>
    </div>
  )
}
