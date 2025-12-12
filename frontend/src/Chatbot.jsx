// import { useState, useEffect, useRef } from 'react';
// import { Link } from 'react-router-dom';
// import './Chatbot.css';
// import * as api from './api';

// function Chatbot() {
//   const [properties, setProperties] = useState([]);
//   const [selectedProperty, setSelectedProperty] = useState('');
//   const [messages, setMessages] = useState([]);
//   const [inputMessage, setInputMessage] = useState('');
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState('');
//   const messagesEndRef = useRef(null);

//   // Load properties on mount
//   useEffect(() => {
//     loadProperties();
//   }, []);

//   // Auto-scroll to bottom when messages change
//   useEffect(() => {
//     scrollToBottom();
//   }, [messages]);

//   const loadProperties = async () => {
//     try {
//       const response = await api.getChatbotProperties();
//       if (response.success && response.properties) {
//         setProperties(response.properties);
//       } else {
//         setProperties([]);
//       }
//     } catch (error) {
//       console.error('Error loading properties:', error);
//       setProperties([]);
//       setError('Failed to load properties. Please refresh the page.');
//     }
//   };

//   const scrollToBottom = () => {
//     messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
//   };

//   const handlePropertyChange = (e) => {
//     setSelectedProperty(e.target.value);
//     setMessages([]);
//     setError('');
    
//     // Add welcome message with suggested prompts
//     if (e.target.value && properties && properties.length > 0) {
//       const property = properties.find(p => p.id === e.target.value);
//       if (property) {
//         setMessages([
//           {
//             type: 'bot',
//             text: `Hi! I'm your virtual assistant for ${property.name}. How can I help you today?`,
//             timestamp: new Date(),
//             showSuggestions: true,
//           }
//         ]);
//       }
//     }
//   };

//   const handleSuggestionClick = (suggestion) => {
//     setInputMessage(suggestion);
//     // Auto-submit
//     setTimeout(() => {
//       const fakeEvent = { preventDefault: () => {} };
//       handleSendMessage(fakeEvent);
//     }, 100);
//   };

//   const suggestions = [
//     "What's the WiFi password?",
//     "When is check-out time?",
//     "How do I use the TV?",
//     "Where can I park?",
//     "What are the house rules?",
//     "How do I get in?",
//   ];

//   const handleSendMessage = async (e) => {
//     if (e && e.preventDefault) {
//       e.preventDefault();
//     }
    
//     const messageToSend = inputMessage.trim();
//     if (!messageToSend) return;
    
//     if (!selectedProperty) {
//       setError('Please select a property first');
//       return;
//     }

//     // Add user message to chat
//     const userMessage = {
//       type: 'user',
//       text: messageToSend,
//       timestamp: new Date(),
//     };
    
//     setMessages(prev => [...prev, userMessage]);
//     setInputMessage('');
//     setLoading(true);
//     setError('');

//     try {
//       const response = await api.sendChatbotMessage(selectedProperty, messageToSend);
      
//       if (response.success) {
//         // Add bot response
//         const botMessage = {
//           type: 'bot',
//           text: response.answer,
//           timestamp: new Date(),
//           sourcesCount: response.sources_count,
//           escalation: response.escalation,
//         };
        
//         setMessages(prev => [...prev, botMessage]);
//       }
//     } catch (error) {
//       setError(`Error: ${error.message}`);
//       const errorMessage = {
//         type: 'bot',
//         text: 'Sorry, I encountered an error. Please try again.',
//         timestamp: new Date(),
//         isError: true,
//       };
//       setMessages(prev => [...prev, errorMessage]);
//     } finally {
//       setLoading(false);
//     }
//   };

//   const formatTime = (date) => {
//     return date.toLocaleTimeString('en-US', { 
//       hour: 'numeric', 
//       minute: '2-digit',
//       hour12: true 
//     });
//   };

//   return (
//     <div className="chatbot-container">
//       <header className="chatbot-header">
//         <div className="header-content">
//           <div>
//             <h1>🏨 SuperHote Guest Assistant</h1>
//             <p>Ask me anything about your property</p>
//           </div>
//           <Link to="/" className="nav-link">
//             ⚙️ Admin Panel
//           </Link>
//         </div>
//       </header>

//       {/* Property Selector - Integrated with Input */}
//       <div className="chat-controls">
//         <div className="property-selector-inline">
//           <label htmlFor="property-select">Property:</label>
//           <select
//             id="property-select"
//             value={selectedProperty}
//             onChange={handlePropertyChange}
//             className="property-dropdown-inline"
//           >
//             <option value="">-- Select property --</option>
//             {(properties || []).map(property => (
//               <option key={property.id} value={property.id}>
//                 {property.name}
//               </option>
//             ))}
//           </select>
//         </div>
//       </div>

//       {error && (
//         <div className="error-banner">
//           ⚠️ {error}
//         </div>
//       )}

//       {/* Chat Area */}
//       <div className="chat-area">
//         {messages.length === 0 ? (
//           <div className="chat-empty-state">
//             <div className="empty-icon">💬</div>
//             <h3>Welcome to SuperHote Guest Chat!</h3>
//             <p>Select your property above and start chatting with our AI assistant.</p>
//           </div>
//         ) : (
//           <div className="messages-container">
//             {messages.map((message, index) => (
//               <div key={index}>
//                 <div
//                   className={`message ${message.type} ${message.isError ? 'error' : ''}`}
//                 >
//                   <div className="message-content">
//                     <div className="message-text">{message.text}</div>
//                     {message.escalation && (
//                       <div className="escalation-box">
//                         <div className="escalation-header">
//                           📞 Need More Help?
//                         </div>
//                         <p>{message.escalation.message}</p>
//                         {message.escalation.contacts && message.escalation.contacts.length > 0 && (
//                           <div className="contact-list">
//                             {message.escalation.contacts.map((contact, idx) => (
//                               <div key={idx} className="contact-item">
//                                 <strong>{contact.name}</strong> ({contact.role})<br />
//                                 📱 {contact.phone}
//                               </div>
//                             ))}
//                           </div>
//                         )}
//                       </div>
//                     )}
//                   </div>
//                   <div className="message-time">{formatTime(message.timestamp)}</div>
//                 </div>
//               </div>
//             ))}
            
//             {loading && (
//               <div className="message bot loading-message">
//                 <div className="message-content">
//                   <div className="typing-indicator">
//                     <span></span>
//                     <span></span>
//                     <span></span>
//                   </div>
//                 </div>
//               </div>
//             )}
            
//             <div ref={messagesEndRef} />
//           </div>
//         )}
//       </div>

//       {/* Input Area - Always Visible */}
//       <form className="chat-input-form" onSubmit={handleSendMessage}>
//         <input
//           type="text"
//           value={inputMessage}
//           onChange={(e) => setInputMessage(e.target.value)}
//           placeholder={selectedProperty ? "Type your question here..." : "Select a property first..."}
//           className="chat-input"
//           disabled={loading || !selectedProperty}
//         />
//         <button
//           type="submit"
//           className="send-button"
//           disabled={loading || !inputMessage.trim() || !selectedProperty}
//           title="Send message"
//         >
//           {loading ? '...' : '➤'}
//         </button>
//       </form>

//       {/* Suggestions below input field */}
//       {selectedProperty && messages.length <= 1 && (
//         <div className="suggestions-container">
//           <p className="suggestions-title">Try asking:</p>
//           <div className="suggestions-chips">
//             {suggestions.map((suggestion, idx) => (
//               <button
//                 key={idx}
//                 className="suggestion-chip"
//                 onClick={() => handleSuggestionClick(suggestion)}
//                 disabled={loading}
//               >
//                 {suggestion}
//               </button>
//             ))}
//           </div>
//         </div>
//       )}
//     </div>
//   );
// }

// export default Chatbot;

import { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import './Chatbot.css';
import * as api from './api';

function Chatbot() {
  const [properties, setProperties] = useState([]);
  const [selectedProperty, setSelectedProperty] = useState('');
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const messagesEndRef = useRef(null);

  // Load properties on mount
  useEffect(() => {
    loadProperties();
  }, []);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const loadProperties = async () => {
    try {
      const response = await api.getChatbotProperties();
      if (response.success && response.properties) {
        setProperties(response.properties);
      } else {
        setProperties([]);
      }
    } catch (error) {
      console.error('Error loading properties:', error);
      setProperties([]);
      setError('Failed to load properties. Please refresh the page.');
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handlePropertyChange = (e) => {
    setSelectedProperty(e.target.value);
    setMessages([]);
    setError('');
    
    // Add welcome message with suggested prompts
    if (e.target.value && properties && properties.length > 0) {
      const property = properties.find(p => p.id === e.target.value);
      if (property) {
        setMessages([
          {
            type: 'bot',
            text: `Hi! I'm your virtual assistant for ${property.name}. How can I help you today?`,
            timestamp: new Date(),
            showSuggestions: true,
          }
        ]);
      }
    }
  };

  const handleSuggestionClick = (suggestion) => {
    setInputMessage(suggestion);
    // Auto-submit
    setTimeout(() => {
      const fakeEvent = { preventDefault: () => {} };
      handleSendMessage(fakeEvent);
    }, 100);
  };

  const suggestions = [
    "What's the WiFi password?",
    "When is check-out time?",
    "How do I use the TV?",
    "Where can I park?",
    "What are the house rules?",
    "How do I get in?",
  ];

  const handleSendMessage = async (e) => {
    if (e && e.preventDefault) {
      e.preventDefault();
    }
    
    const messageToSend = inputMessage.trim();
    if (!messageToSend) return;
    
    if (!selectedProperty) {
      setError('Please select a property first');
      return;
    }

    // Add user message to chat
    const userMessage = {
      type: 'user',
      text: messageToSend,
      timestamp: new Date(),
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setLoading(true);
    setError('');

    try {
      const response = await api.sendChatbotMessage(selectedProperty, messageToSend);
      
      if (response.success) {
        // Add bot response
        const botMessage = {
          type: 'bot',
          text: response.answer,
          timestamp: new Date(),
          sourcesCount: response.sources_count,
          escalation: response.escalation,
        };
        
        setMessages(prev => [...prev, botMessage]);
      }
    } catch (error) {
      setError(`Error: ${error.message}`);
      const errorMessage = {
        type: 'bot',
        text: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date(),
        isError: true,
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (date) => {
    return date.toLocaleTimeString('en-US', { 
      hour: 'numeric', 
      minute: '2-digit',
      hour12: true 
    });
  };

  return (
    <div className="chatbot-container">
      <header className="chatbot-header">
        <div className="header-content">
          <div>
            <h1>🏨 SuperHote Guest Assistant</h1>
            <p>Ask me anything about your property</p>
          </div>
          <Link to="/" className="nav-link">
            ⚙️ Admin Panel
          </Link>
        </div>
      </header>

      {/* Property Selector - Integrated with Input */}
      <div className="chat-controls">
        <div className="property-selector-inline">
          <label htmlFor="property-select">Property:</label>
          <select
            id="property-select"
            value={selectedProperty}
            onChange={handlePropertyChange}
            className="property-dropdown-inline"
          >
            <option value="">-- Select property --</option>
            {(properties || []).map(property => (
              <option key={property.id} value={property.id}>
                {property.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && (
        <div className="error-banner">
          ⚠️ {error}
        </div>
      )}

      {/* Chat Area */}
      <div className="chat-area">
        {messages.length === 0 ? (
          <div className="chat-empty-state">
            <div className="empty-icon">💬</div>
            <h3>Welcome to SuperHote Guest Chat!</h3>
            <p>Select your property above and start chatting with our AI assistant.</p>
          </div>
        ) : (
          <div className="messages-container">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`message ${message.type} ${message.isError ? 'error' : ''}`}
              >
                <div className="message-content">
                  <div className="message-text">{message.text}</div>
                  {message.escalation && (
                    <div className="escalation-box">
                      <div className="escalation-header">
                        📞 Need More Help?
                      </div>
                      <p>{message.escalation.message}</p>
                      {message.escalation.contacts && message.escalation.contacts.length > 0 && (
                        <div className="contact-list">
                          {message.escalation.contacts.map((contact, idx) => (
                            <div key={idx} className="contact-item">
                              <strong>{contact.name}</strong> ({contact.role})<br />
                              📱 {contact.phone}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
                <div className="message-time">{formatTime(message.timestamp)}</div>
              </div>
            ))}
            
            {loading && (
              <div className="message bot loading-message">
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input Area - Always Visible */}
      <form className="chat-input-form" onSubmit={handleSendMessage}>
        <input
          type="text"
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          placeholder={selectedProperty ? "Type your question here..." : "Select a property first..."}
          className="chat-input"
          disabled={loading || !selectedProperty}
        />
        <button
          type="submit"
          className="send-button"
          disabled={loading || !inputMessage.trim() || !selectedProperty}
          title="Send message"
        >
          {loading ? '...' : '➤'}
        </button>
      </form>

      {/* Suggestions below input field - Always shown when property is selected */}
      {selectedProperty && (
        <div className="suggestions-container">
          <p className="suggestions-title">Try asking:</p>
          <div className="suggestions-chips">
            {suggestions.map((suggestion, idx) => (
              <button
                key={idx}
                className="suggestion-chip"
                onClick={() => handleSuggestionClick(suggestion)}
                disabled={loading}
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Chatbot;