import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Mic, Square, Volume2, User, Bot, X } from 'lucide-react';
import axios from 'axios';

interface Message {
  id: string;
  role: 'user' | 'ai';
  content: string;
  audioUrl?: string;
}

interface ChatInterfaceProps {
  candidates: any[];
  onClose: () => void;
}

export default function ChatInterface({ candidates, onClose }: ChatInterfaceProps) {
  const isMulti = candidates.length > 1;
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'ai',
      content: isMulti 
        ? `Hello! I've analyzed all ${candidates.length} candidates. I can compare them, rank them, or answer questions about their collective skills. How can I help?`
        : `Hello! I'm ready to interview ${candidates[0]?.name} or answer your questions about their profile.`
    }
  ]);
  const [input, setInput] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [liveTranscript, setLiveTranscript] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const speak = (text: string) => {
    if (!('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'en-US';
    window.speechSynthesis.speak(utterance);
  };

  const handleSendText = async (overrideInput?: string) => {
    const messageText = overrideInput || input;
    if (!messageText.trim() || isLoading) return;
    
    const userMsg: Message = { id: Date.now().toString(), role: 'user', content: messageText };
    setMessages(prev => [...prev, userMsg]);
    if (!overrideInput) setInput('');
    setIsLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/api/chat', {
        message: userMsg.content,
        history: messages.map(m => ({ role: m.role, content: m.content })),
        resume_data: isMulti ? candidates : candidates[0]
      });

      const aiMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: 'ai',
        content: response.data.response
      };
      setMessages(prev => [...prev, aiMsg]);
      speak(response.data.response);
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, { id: Date.now().toString(), role: 'ai', content: 'Sorry, I encountered an error.' }]);
    } finally {
      setIsLoading(false);
    }
  };

  const silenceTimerRef = useRef<NodeJS.Timeout | null>(null);

  const startListening = () => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Browser does not support Speech Recognition.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = true;
    recognition.continuous = true; // More powerful: continuous listening
    
    recognition.onstart = () => {
      setIsListening(true);
      setInput("");
      setLiveTranscript("");
    };

    recognition.onresult = (event: any) => {
      let interimTranscript = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          finalTranscript += event.results[i][0].transcript;
        } else {
          interimTranscript += event.results[i][0].transcript;
        }
      }
      
      const fullTranscript = finalTranscript || interimTranscript;
      setInput(fullTranscript);
      setLiveTranscript(fullTranscript); // Update live bubble

      if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
      silenceTimerRef.current = setTimeout(() => {
        if (fullTranscript.trim()) {
          handleSendText(fullTranscript);
          recognition.stop();
          setLiveTranscript(""); // Clear bubble after sending
        }
      }, 1500);
    };

    recognition.onend = () => {
      setIsListening(false);
      setLiveTranscript("");
      if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
    };

    recognition.start();
  };

  return (
    <motion.div 
      initial={{ opacity: 0, x: 300 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 300 }}
      className="fixed top-0 right-0 h-full w-[450px] bg-neutral-900 border-l border-neutral-800 shadow-2xl flex flex-col z-50 font-sans"
    >
      <div className="flex items-center justify-between p-4 border-b border-neutral-800 bg-neutral-950">
        <div className="flex items-center gap-3">
          <div className="flex -space-x-3 overflow-hidden">
            {candidates.slice(0, 3).map((c, i) => (
              <img 
                key={i}
                src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${encodeURIComponent(c.name)}&backgroundColor=e0e7ff`} 
                alt="Avatar" 
                className="w-10 h-10 rounded-full border-2 border-neutral-900 bg-white"
              />
            ))}
            {candidates.length > 3 && (
              <div className="w-10 h-10 rounded-full bg-neutral-800 border-2 border-neutral-900 flex items-center justify-center text-[10px] font-bold text-neutral-400">
                +{candidates.length - 3}
              </div>
            )}
          </div>
          <div>
            <h3 className="font-bold text-sm leading-tight">
              {isMulti ? "Multi-Candidate Analysis" : candidates[0]?.name}
            </h3>
            <p className="text-[10px] text-neutral-500 uppercase tracking-wider font-bold mt-0.5">
              {isMulti ? `${candidates.length} Profiles Selected` : "Candidate Interview"}
            </p>
          </div>
        </div>
        <button onClick={onClose} className="p-2 hover:bg-neutral-800 rounded-full text-neutral-400 transition-colors">
          <X size={20} />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-neutral-950/50">
        <AnimatePresence>
          {messages.map((msg) => (
            <motion.div
              key={msg.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div className={`flex gap-3 max-w-[85%] ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${msg.role === 'user' ? 'bg-purple-600' : 'bg-neutral-800 border border-neutral-700'}`}>
                  {msg.role === 'user' ? <User size={14} /> : <Bot size={14} />}
                </div>
                <div className={`p-3 rounded-2xl ${msg.role === 'user' ? 'bg-purple-600 text-white rounded-tr-none' : 'bg-neutral-800 border border-neutral-700 text-neutral-100 rounded-tl-none'}`}>
                  <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                </div>
              </div>
            </motion.div>
          ))}
          
          {/* Live Transcription Bubble */}
          {isListening && liveTranscript && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="flex justify-end"
            >
              <div className="flex gap-3 max-w-[85%] flex-row-reverse">
                <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center flex-shrink-0 animate-pulse">
                  <Mic size={14} />
                </div>
                <div className="p-3 rounded-2xl bg-blue-600/20 border border-blue-500/30 text-blue-100 rounded-tr-none italic shadow-[0_0_15px_rgba(59,130,246,0.1)]">
                  <p className="text-sm">{liveTranscript}...</p>
                </div>
              </div>
            </motion.div>
          )}
          {isLoading && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex justify-start">
              <div className="flex gap-3 max-w-[85%]">
                <div className="w-8 h-8 rounded-full bg-neutral-800 border border-neutral-700 flex items-center justify-center flex-shrink-0">
                  <Bot size={14} />
                </div>
                <div className="p-4 rounded-2xl bg-neutral-800 border border-neutral-700 rounded-tl-none flex gap-1">
                  <span className="w-2 h-2 bg-neutral-500 rounded-full animate-bounce"></span>
                  <span className="w-2 h-2 bg-neutral-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></span>
                  <span className="w-2 h-2 bg-neutral-500 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></span>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        <div ref={messagesEndRef} />
      </div>

      <div className="p-4 bg-neutral-950 border-t border-neutral-800">
        {/* Voice Waveform Animation */}
        <AnimatePresence>
          {isListening && (
            <motion.div 
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="flex items-center justify-center gap-1 mb-4 h-8"
            >
              {[1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
                <motion.div
                  key={i}
                  animate={{ height: [8, 24, 8] }}
                  transition={{ 
                    duration: 0.5, 
                    repeat: Infinity, 
                    delay: i * 0.05,
                    ease: "easeInOut"
                  }}
                  className="w-1 bg-blue-500 rounded-full"
                />
              ))}
              <span className="ml-3 text-xs font-medium text-blue-400 uppercase tracking-widest">Listening...</span>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="flex items-center gap-3 bg-neutral-900 border border-neutral-800 p-2 rounded-2xl">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSendText()}
            placeholder={isListening ? "Listening..." : "Type or speak to analyze..."}
            className="flex-1 bg-transparent border-none outline-none px-3 text-sm placeholder:text-neutral-600"
          />
          
          <div className="flex items-center gap-1">
            <button 
              onClick={startListening}
              className={`p-3 rounded-xl transition-all duration-300 ${
                isListening 
                  ? 'bg-blue-500 text-white shadow-[0_0_15px_rgba(59,130,246,0.5)] scale-110' 
                  : 'bg-neutral-800 text-neutral-400 hover:text-blue-400 hover:bg-neutral-700'
              }`}
              title="Start Voice Analysis"
            >
              <Mic size={20} />
            </button>
            
            <button 
              onClick={() => handleSendText()}
              disabled={!input.trim() || isLoading}
              className="p-3 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-30 disabled:grayscale rounded-xl text-white transition-all active:scale-95"
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
