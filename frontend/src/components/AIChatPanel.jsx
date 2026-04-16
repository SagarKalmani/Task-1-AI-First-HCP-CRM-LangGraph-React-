import React, { useState, useRef, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { Send, Bot, Sparkles, User, Loader2 } from 'lucide-react';
import { sendChatMessage, addUserMessage } from '../redux/slices/chatSlice';
import './AIChatPanel.css';

const AIChatPanel = () => {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);
  const dispatch = useDispatch();
  
  const { messages, loading, sessionId } = useSelector(state => state.chat);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    dispatch(addUserMessage(input));
    dispatch(sendChatMessage({ message: input, sessionId }));
    setInput('');
  };

  return (
    <div className="ai-chat-panel">
      <div className="chat-header">
        <div className="chat-title">
          <div className="bot-icon-container">
            <Bot size={20} className="text-accent" />
          </div>
          <h3>AI Assistant</h3>
        </div>
        <span className="chat-status">Powered by LangGraph</span>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="instruction-box" style={{ padding: '15px', border: '1px solid #e2e8f0', borderRadius: '8px', backgroundColor: '#f8fafc', color: '#444', marginBottom: '15px', fontSize: '13px' }}>
            <p>Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.</p>
          </div>
        )}
        {messages.map((msg, idx) => (
          <div key={idx} className={`message-wrapper ${msg.role}`}>
            <div className={`message-bubble ${msg.role}`}>
              {msg.role === 'assistant' && (
                <div className="message-icon">
                  <Sparkles size={14} />
                </div>
              )}
              <div className="message-content">
                {msg.content.split('\n').map((line, i) => (
                  <p key={i}>{line}</p>
                ))}
              </div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="message-wrapper assistant">
            <div className="message-bubble assistant loading-bubble">
              <Loader2 className="animate-spin text-accent" size={18} />
              <span>Thinking...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-area" onSubmit={handleSend}>
        <input
          type="text"
          className="chat-input"
          placeholder="Describe interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button 
          type="submit" 
          className="chat-submit-btn" 
          disabled={!input.trim() || loading}
          style={{ display: 'flex', alignItems: 'center', gap: '5px', padding: '8px 16px', background: '#64748b', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
        >
          <span style={{ fontWeight: 'bold' }}>A</span> Log
        </button>
      </form>
    </div>
  );
};

export default AIChatPanel;
