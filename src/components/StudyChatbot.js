import React, { useState, useRef, useEffect } from 'react';
import { MessageCircle, Send, Bot, User } from 'lucide-react';

const StudyChatbot = () => {
  const [chatMessages, setChatMessages] = useState([
    { 
      type: 'bot', 
      message: 'Hi! I\'m your AI study assistant powered by Llama-2. Ask me anything about your studies!',
      timestamp: new Date()
    }
  ]);
  const [chatInput, setChatInput] = useState('');
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [studyContext, setStudyContext] = useState('');
  const messagesEndRef = useRef(null);

  // Auto scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatMessages]);

  // Send chat message
  const sendChatMessage = async () => {
    if (!chatInput.trim()) return;

    const userMessage = chatInput.trim();
    const newUserMessage = {
      type: 'user',
      message: userMessage,
      timestamp: new Date()
    };

    setChatMessages(prev => [...prev, newUserMessage]);
    setChatInput('');
    setIsChatLoading(true);

    try {
      console.log('Sending chat message:', userMessage);

      const response = await fetch('http://localhost:5000/api/chat-with-llama', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage,
          context: studyContext || 'General study topics',
          previous_messages: chatMessages.slice(-5) // Send last 5 messages for context
        })
      });

      console.log('Chat response status:', response.status);
      const data = await response.json();
      console.log('Chat response data:', data);

      const botMessage = {
        type: 'bot',
        message: data.success ? data.response : 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date()
      };

      setChatMessages(prev => [...prev, botMessage]);

    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        type: 'bot',
        message: 'Sorry, I\'m having trouble connecting to the server. Please make sure the backend is running and try again.',
        timestamp: new Date()
      };
      setChatMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsChatLoading(false);
    }
  };

  // Handle Enter key press
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendChatMessage();
    }
  };

  // Quick action buttons
  const quickActions = [
    "Explain this topic in simple terms",
    "Create practice questions",
    "Summarize key points",
    "Give me study tips"
  ];

  const handleQuickAction = (action) => {
    setChatInput(action);
  };

  // Clear chat
  const clearChat = () => {
    setChatMessages([
      { 
        type: 'bot', 
        message: 'Hi! I\'m your AI study assistant powered by Llama-2. Ask me anything about your studies!',
        timestamp: new Date()
      }
    ]);
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8">
      <div className="flex items-center justify-between mb-8">
        <div className="flex items-center space-x-3">
          <div className="bg-green-100 p-3 rounded-full">
            <MessageCircle className="h-8 w-8 text-green-600" />
          </div>
          <div>
            <h4 className="text-2xl font-bold text-gray-900">AI Study Assistant</h4>
            <p className="text-gray-600">Get instant answers powered by Llama-2</p>
          </div>
        </div>
        <button
          onClick={clearChat}
          className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
        >
          Clear Chat
        </button>
      </div>

      {/* Study Context Input */}
      <div className="mb-6">
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          Study Context (Optional)
        </label>
        <input
          type="text"
          value={studyContext}
          onChange={(e) => setStudyContext(e.target.value)}
          placeholder="e.g., Mathematics, Biology, History..."
          className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:ring-2 focus:ring-green-100 focus:border-green-500 transition-all"
        />
      </div>
      
      {/* Chat Container */}
      <div className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-xl border-2 border-gray-200 h-96 flex flex-col">
        {/* Chat Header */}
        <div className="bg-gradient-to-r from-green-500 to-emerald-500 text-white p-4 rounded-t-xl">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-green-200 rounded-full animate-pulse"></div>
            <span className="font-semibold">AI Assistant Online</span>
            <span className="text-green-100 text-sm ml-auto">
              {chatMessages.length - 1} messages
            </span>
          </div>
        </div>
        
        {/* Chat Messages */}
        <div className="flex-1 p-4 overflow-y-auto space-y-4">
          {chatMessages.map((msg, index) => (
            <div
              key={index}
              className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div className={`flex items-start space-x-2 max-w-xs lg:max-w-sm`}>
                {msg.type === 'bot' && (
                  <div className="bg-green-500 p-2 rounded-full">
                    <Bot className="h-4 w-4 text-white" />
                  </div>
                )}
                
                <div
                  className={`px-4 py-3 rounded-2xl shadow-sm ${
                    msg.type === 'user'
                      ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white'
                      : 'bg-white text-gray-800 border border-gray-200'
                  }`}
                >
                  <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.message}</p>
                  <p className={`text-xs mt-1 ${
                    msg.type === 'user' ? 'text-blue-100' : 'text-gray-500'
                  }`}>
                    {msg.timestamp.toLocaleTimeString()}
                  </p>
                </div>

                {msg.type === 'user' && (
                  <div className="bg-blue-500 p-2 rounded-full">
                    <User className="h-4 w-4 text-white" />
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {/* Loading indicator */}
          {isChatLoading && (
            <div className="flex justify-start">
              <div className="flex items-start space-x-2">
                <div className="bg-green-500 p-2 rounded-full">
                  <Bot className="h-4 w-4 text-white" />
                </div>
                <div className="bg-white text-gray-800 px-4 py-3 rounded-2xl border border-gray-200">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-green-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-green-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                    <div className="w-2 h-2 bg-green-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                  </div>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>
        
        {/* Chat Input */}
        <div className="border-t-2 border-gray-200 p-4 bg-white rounded-b-xl">
          <div className="flex space-x-3">
            <textarea
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask me anything about your studies..."
              className="flex-1 px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-4 focus:ring-green-100 focus:border-green-500 transition-all resize-none"
              rows="1"
              style={{ minHeight: '48px', maxHeight: '120px' }}
            />
            <button
              onClick={sendChatMessage}
              disabled={!chatInput.trim() || isChatLoading}
              className="bg-gradient-to-r from-green-500 to-emerald-500 text-white px-6 py-3 rounded-xl hover:from-green-600 hover:to-emerald-600 disabled:from-gray-400 disabled:to-gray-400 disabled:cursor-not-allowed transition-all transform hover:scale-105"
            >
              <Send className="h-5 w-5" />
            </button>
          </div>
        </div>
      </div>
      
      {/* Quick Actions */}
      <div className="mt-6">
        <p className="text-sm font-semibold text-gray-700 mb-3">Quick Actions:</p>
        <div className="grid grid-cols-2 gap-3">
          {quickActions.map((action, index) => (
            <button
              key={index}
              onClick={() => handleQuickAction(action)}
              className="px-4 py-2 bg-green-50 text-green-700 rounded-lg hover:bg-green-100 transition-colors text-sm font-medium text-left"
            >
              {action}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default StudyChatbot;