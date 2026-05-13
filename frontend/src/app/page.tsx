"use client";

import React, { useState, useCallback, useMemo } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Upload, FileText, User, X, Briefcase, GraduationCap, 
  Mic, Search, Filter, BarChart2, CheckSquare, Square, 
  ShieldCheck, LayoutDashboard, Settings, LogOut, ChevronDown
} from 'lucide-react';
import axios from 'axios';
import ChatInterface from '@/components/ChatInterface'; // Assuming this exists

export default function EnterpriseDashboard() {
  // Navigation & Auth State (Mocked)
  const [activeTab, setActiveTab] = useState('dashboard');
  const [user] = useState({ name: "Senior HR", role: "Administrator", avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=HR&backgroundColor=4f46e5" });

  // Upload State
  const [files, setFiles] = useState<File[]>([]);
  const [uploading, setUploading] = useState(false);
  const [candidates, setCandidates] = useState<any[]>([]);
  
  // Interaction State
  const [selectedCandidate, setSelectedCandidate] = useState<any | null>(null);
  const [comparing, setComparing] = useState<any[]>([]);
  const [showCompareModal, setShowCompareModal] = useState(false);

  // Search & Filter State
  const [searchTerm, setSearchTerm] = useState("");
  const [minAts, setMinAts] = useState(0);
  const [sortBy, setSortBy] = useState("ats_desc"); // ats_desc, name_asc

  const onDrop = useCallback((acceptedFiles: File[]) => {
    setFiles(prev => {
      const newFiles = [...prev, ...acceptedFiles];
      return newFiles;
    });
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    }
  });

  const removeFile = (name: string) => setFiles(files.filter(f => f.name !== name));

  const handleUpload = async () => {
    if (files.length === 0) return;
    setUploading(true);
    
    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });
      
      const response = await axios.post('http://localhost:8000/api/upload/multiple', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      if (response.data && response.data.results) {
        const results = response.data.results.map((res: any, i: number) => {
          const data = res.analysis;
          return {
            id: Date.now() + i,
            name: data.candidate_name,
            filename: res.file_name,
            age: data.age !== "Unknown" ? data.age : "N/A",
            email: data.email,
            phone: data.phone,
            skills: data.skills || [],
            education: data.education || [],
            experience: data.job_titles || [],
            strengths: data.strengths || [],
            redFlags: data.red_flags || [],
            atsScore: data.ats_score || 0
          };
        });
        setCandidates(results);
      }
    } catch (error) {
      console.error("Error uploading files:", error);
    } finally {
      setUploading(false);
      setFiles([]);
    }
  };

  const toggleCompare = (cand: any) => {
    setComparing(prev => {
      const exists = prev.find(c => c.id === cand.id);
      if (exists) return prev.filter(c => c.id !== cand.id);
      return [...prev, cand];
    });
  };

  // Filter and Sort Candidates
  const filteredCandidates = useMemo(() => {
    let result = candidates.filter(c => {
      const matchesSearch = c.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
                            c.skills.some((s: string) => s.toLowerCase().includes(searchTerm.toLowerCase()));
      const matchesAts = c.atsScore >= minAts;
      return matchesSearch && matchesAts;
    });

    if (sortBy === "ats_desc") result.sort((a, b) => b.atsScore - a.atsScore);
    if (sortBy === "name_asc") result.sort((a, b) => a.name.localeCompare(b.name));

    return result;
  }, [candidates, searchTerm, minAts, sortBy]);

  return (
    <div className="min-h-screen bg-[#0a0a0a] text-white flex font-sans selection:bg-indigo-500/30">
      
      {/* Sidebar Navigation */}
      <aside className="w-64 border-r border-neutral-800 bg-[#0f0f11] flex flex-col hidden md:flex">
        <div className="p-6 border-b border-neutral-800 flex items-center gap-3">
          <div className="w-8 h-8 rounded bg-indigo-600 flex items-center justify-center font-bold">R</div>
          <h1 className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 to-purple-400">ResumeProbe</h1>
        </div>
        
        <nav className="flex-1 p-4 space-y-2">
          <button className="w-full flex items-center gap-3 px-4 py-3 bg-indigo-500/10 text-indigo-400 rounded-lg font-medium transition-colors">
            <LayoutDashboard size={20} /> Dashboard
          </button>
          <button className="w-full flex items-center gap-3 px-4 py-3 text-neutral-400 hover:text-white hover:bg-neutral-800/50 rounded-lg font-medium transition-colors">
            <User size={20} /> Candidates
          </button>
          <button className="w-full flex items-center gap-3 px-4 py-3 text-neutral-400 hover:text-white hover:bg-neutral-800/50 rounded-lg font-medium transition-colors">
            <ShieldCheck size={20} /> Authentication
          </button>
          <button className="w-full flex items-center gap-3 px-4 py-3 text-neutral-400 hover:text-white hover:bg-neutral-800/50 rounded-lg font-medium transition-colors">
            <Settings size={20} /> Settings
          </button>
        </nav>

        <div className="p-4 border-t border-neutral-800">
          <div className="flex items-center gap-3 p-3 bg-neutral-900 rounded-lg">
            <img src={user.avatar} alt="HR" className="w-10 h-10 rounded-full bg-neutral-800" />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-bold truncate">{user.name}</p>
              <p className="text-xs text-neutral-400 truncate">{user.role}</p>
            </div>
            <LogOut size={16} className="text-neutral-500 hover:text-red-400 cursor-pointer" />
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col h-screen overflow-hidden">
        {/* Top Header */}
        <header className="h-16 border-b border-neutral-800 flex items-center justify-between px-8 bg-[#0f0f11]/80 backdrop-blur-md">
          <h2 className="text-lg font-semibold text-neutral-200">Candidate Screening Hub</h2>
          <div className="flex gap-4">
            {comparing.length > 0 && (
              <button 
                onClick={() => setShowCompareModal(true)}
                className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-sm font-medium transition-all shadow-[0_0_15px_rgba(79,70,229,0.3)]"
              >
                <BarChart2 size={16} />
                Compare ({comparing.length})
              </button>
            )}
          </div>
        </header>

        {/* Scrollable Content */}
        <div className="flex-1 overflow-y-auto p-8">
          
          {/* Upload Section */}
          {candidates.length === 0 ? (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="max-w-4xl mx-auto mt-10">
              <div className="text-center mb-10">
                <h2 className="text-3xl font-extrabold mb-3">Upload Resumes for AI Analysis</h2>
                <p className="text-neutral-400">Our AI uses advanced NLP to extract skills, rank candidates, and generate personalized interview questions.</p>
              </div>

              <div 
                {...getRootProps()} 
                className={`border-2 border-dashed rounded-2xl p-16 text-center cursor-pointer transition-all duration-300 ${
                  isDragActive ? 'border-indigo-500 bg-indigo-500/10 scale-[1.02]' : 'border-neutral-700 hover:border-neutral-500 hover:bg-neutral-900/50'
                }`}
              >
                <input {...getInputProps()} />
                <div className="w-20 h-20 bg-indigo-500/10 rounded-full flex items-center justify-center mx-auto mb-6">
                  <Upload className="h-10 w-10 text-indigo-400" />
                </div>
                <p className="text-2xl font-bold mb-2">Drag & Drop CVs here</p>
                <p className="text-neutral-500 text-lg">or click to browse (PDF, DOCX)</p>
              </div>

              <AnimatePresence>
                {files.length > 0 && (
                  <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} className="mt-8">
                    <div className="grid grid-cols-2 gap-4 mb-6">
                      {files.map((file) => (
                        <div key={file.name} className="flex items-center justify-between p-4 bg-neutral-900/80 rounded-xl border border-neutral-800">
                          <div className="flex items-center space-x-3 overflow-hidden">
                            <FileText className="text-indigo-400 flex-shrink-0" />
                            <span className="truncate text-sm font-medium">{file.name}</span>
                          </div>
                          <button onClick={(e) => { e.stopPropagation(); removeFile(file.name); }} className="p-2 hover:bg-neutral-800 rounded-full text-neutral-500 hover:text-red-400">
                            <X size={16} />
                          </button>
                        </div>
                      ))}
                    </div>
                    <button 
                      onClick={handleUpload}
                      disabled={uploading}
                      className="w-full py-4 bg-indigo-600 rounded-xl font-bold text-lg hover:bg-indigo-500 transition-all flex items-center justify-center shadow-lg shadow-indigo-600/20 disabled:opacity-50"
                    >
                      {uploading ? "Analyzing & Ranking Candidates..." : `Process ${files.length} Candidates`}
                    </button>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ) : (
            /* Dashboard View */
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6 max-w-7xl mx-auto">
              
              {/* Toolbar */}
              <div className="flex flex-col md:flex-row gap-4 justify-between bg-neutral-900/50 p-4 rounded-xl border border-neutral-800">
                <div className="flex-1 relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-500" size={18} />
                  <input 
                    type="text" 
                    placeholder="Search by name or skills..." 
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="w-full pl-10 pr-4 py-2.5 bg-[#0a0a0a] border border-neutral-800 rounded-lg text-sm focus:outline-none focus:border-indigo-500 transition-colors"
                  />
                </div>
                <div className="flex gap-4">
                  <button 
                    onClick={() => setSelectedCandidate('all')}
                    className="flex items-center gap-2 px-4 py-2 bg-indigo-600/10 hover:bg-indigo-600/20 text-indigo-400 border border-indigo-500/20 rounded-lg text-sm font-bold transition-all"
                  >
                    <MessageSquare size={16} /> Analyze All ({filteredCandidates.length})
                  </button>
                  <div className="flex items-center gap-2 bg-[#0a0a0a] border border-neutral-800 rounded-lg px-3">
                    <Filter size={16} className="text-neutral-500" />
                    <span className="text-sm text-neutral-400">Min ATS:</span>
                    <select 
                      value={minAts} 
                      onChange={(e) => setMinAts(Number(e.target.value))}
                      className="bg-transparent text-sm font-medium focus:outline-none py-2.5"
                    >
                      <option value={0}>All</option>
                      <option value={50}>50+</option>
                      <option value={70}>70+</option>
                      <option value={85}>85+</option>
                    </select>
                  </div>
                  <div className="flex items-center gap-2 bg-[#0a0a0a] border border-neutral-800 rounded-lg px-3">
                    <span className="text-sm text-neutral-400">Sort:</span>
                    <select 
                      value={sortBy} 
                      onChange={(e) => setSortBy(e.target.value)}
                      className="bg-transparent text-sm font-medium focus:outline-none py-2.5"
                    >
                      <option value="ats_desc">Highest Score</option>
                      <option value="name_asc">Name (A-Z)</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                <AnimatePresence>
                  {filteredCandidates.map((cand, idx) => {
                    const isSelectedForCompare = comparing.some(c => c.id === cand.id);
                    
                    return (
                      <motion.div 
                        layout
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.9 }}
                        key={cand.id} 
                        className={`bg-[#0f0f11] border rounded-2xl overflow-hidden transition-all duration-300 ${
                          isSelectedForCompare ? 'border-indigo-500 shadow-[0_0_20px_rgba(79,70,229,0.15)]' : 'border-neutral-800 hover:border-neutral-600'
                        }`}
                      >
                        {/* Card Header */}
                        <div className="p-5 border-b border-neutral-800/50 flex justify-between items-start relative overflow-hidden">
                          {/* Background Glow based on score */}
                          <div className={`absolute -top-10 -right-10 w-32 h-32 blur-[50px] opacity-20 ${
                            cand.atsScore > 75 ? 'bg-green-500' : cand.atsScore > 50 ? 'bg-yellow-500' : 'bg-red-500'
                          }`} />
                          
                          <div className="flex gap-4 items-center z-10">
                            <img 
                              src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${encodeURIComponent(cand.name)}&backgroundColor=e0e7ff`} 
                              alt={cand.name}
                              className="w-14 h-14 rounded-xl shadow-md bg-white object-cover"
                            />
                            <div>
                              <h3 className="font-bold text-lg leading-tight truncate w-32">{cand.name}</h3>
                              <p className="text-xs text-neutral-400 mt-1">Age: {cand.age}</p>
                            </div>
                          </div>
                          <div className="flex flex-col items-end z-10 gap-2">
                            <button onClick={() => toggleCompare(cand)} className="text-neutral-500 hover:text-indigo-400" title="Compare">
                              {isSelectedForCompare ? <CheckSquare size={20} className="text-indigo-500" /> : <Square size={20} />}
                            </button>
                            <span className={`px-2 py-1 rounded text-xs font-bold border ${
                              cand.atsScore > 75 ? 'bg-green-500/10 text-green-400 border-green-500/20' : 
                              cand.atsScore > 50 ? 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20' : 
                              'bg-red-500/10 text-red-400 border-red-500/20'
                            }`}>
                              ATS: {cand.atsScore}
                            </span>
                          </div>
                        </div>

                        {/* Card Body */}
                        <div className="p-5 space-y-5">
                          <div>
                            <p className="text-xs font-bold text-neutral-500 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                              <Briefcase size={14} /> Top Skills
                            </p>
                            <div className="flex flex-wrap gap-1.5">
                              {cand.skills.slice(0, 5).map((skill: string) => (
                                <span key={skill} className="px-2.5 py-1 bg-neutral-800 text-neutral-300 rounded-md text-xs font-medium">
                                  {skill}
                                </span>
                              ))}
                              {cand.skills.length > 5 && (
                                <span className="px-2.5 py-1 bg-neutral-900 text-neutral-500 border border-neutral-800 rounded-md text-xs">
                                  +{cand.skills.length - 5} more
                                </span>
                              )}
                            </div>
                          </div>
                          
                          <div>
                            <p className="text-xs font-bold text-neutral-500 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                              <GraduationCap size={14} /> Education
                            </p>
                            <p className="text-sm text-neutral-300 line-clamp-1">{cand.education[0] || "Not detected"}</p>
                          </div>

                          <div className="pt-2 flex gap-3">
                            <button 
                              onClick={() => setSelectedCandidate(cand)}
                              className="flex-1 py-2.5 bg-indigo-600/10 hover:bg-indigo-600/20 text-indigo-400 rounded-xl text-sm font-semibold transition-colors flex items-center justify-center gap-2"
                            >
                              <Mic size={16} /> AI Interview
                            </button>
                          </div>
                        </div>
                      </motion.div>
                    );
                  })}
                </AnimatePresence>
              </div>

              {filteredCandidates.length === 0 && (
                <div className="text-center py-20 text-neutral-500">
                  <Search size={48} className="mx-auto mb-4 opacity-20" />
                  <p>No candidates match your filters.</p>
                </div>
              )}

              <div className="flex justify-center mt-10 pb-10">
                 <button onClick={() => setCandidates([])} className="px-6 py-2.5 border border-neutral-800 rounded-xl hover:bg-neutral-900 transition-colors text-sm font-medium text-neutral-400 hover:text-white">
                   Start New Upload Session
                 </button>
              </div>
            </motion.div>
          )}
        </div>
      </main>

      {/* Comparison Modal */}
      <AnimatePresence>
        {showCompareModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
            <motion.div 
              initial={{ opacity: 0, scale: 0.95 }} 
              animate={{ opacity: 1, scale: 1 }} 
              exit={{ opacity: 0, scale: 0.95 }}
              className="bg-[#0f0f11] border border-neutral-800 rounded-2xl w-full max-w-5xl max-h-[90vh] flex flex-col overflow-hidden shadow-2xl"
            >
              <div className="p-5 border-b border-neutral-800 flex justify-between items-center bg-[#0a0a0a]">
                <h2 className="text-xl font-bold flex items-center gap-2"><BarChart2 className="text-indigo-500"/> Candidate Comparison</h2>
                <button onClick={() => setShowCompareModal(false)} className="p-2 hover:bg-neutral-800 rounded-full text-neutral-400">
                  <X size={20} />
                </button>
              </div>
              
              <div className="p-6 overflow-y-auto flex-1">
                <div className="grid gap-6" style={{ gridTemplateColumns: `150px repeat(${comparing.length}, minmax(0, 1fr))` }}>
                  
                  {/* Headers */}
                  <div className="font-bold text-neutral-500 pt-4 border-b border-neutral-800">Criteria</div>
                  {comparing.map(c => (
                    <div key={c.id} className="text-center pb-4 border-b border-neutral-800">
                      <img src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${encodeURIComponent(c.name)}&backgroundColor=e0e7ff`} alt="Avatar" className="w-16 h-16 rounded-xl mx-auto mb-3 bg-white" />
                      <h3 className="font-bold truncate">{c.name}</h3>
                      <button onClick={() => toggleCompare(c)} className="text-xs text-red-400 hover:text-red-300 mt-2">Remove</button>
                    </div>
                  ))}

                  {/* ATS Score */}
                  <div className="font-medium text-neutral-400 flex items-center border-b border-neutral-800/50 py-4">ATS Score</div>
                  {comparing.map(c => (
                    <div key={c.id} className="flex items-center justify-center border-b border-neutral-800/50 py-4">
                      <span className={`text-xl font-black ${c.atsScore > 75 ? 'text-green-400' : c.atsScore > 50 ? 'text-yellow-400' : 'text-red-400'}`}>
                        {c.atsScore}
                      </span>
                    </div>
                  ))}

                  {/* Age */}
                  <div className="font-medium text-neutral-400 flex items-center border-b border-neutral-800/50 py-4">Age</div>
                  {comparing.map(c => (
                    <div key={c.id} className="text-center border-b border-neutral-800/50 py-4 text-sm font-medium">{c.age}</div>
                  ))}

                  {/* Skills */}
                  <div className="font-medium text-neutral-400 pt-4 border-b border-neutral-800/50 py-4">Top Skills</div>
                  {comparing.map(c => (
                    <div key={c.id} className="border-b border-neutral-800/50 py-4">
                      <div className="flex flex-wrap gap-1 justify-center">
                        {c.skills.slice(0, 6).map((s:string) => (
                          <span key={s} className="px-2 py-0.5 bg-neutral-800 rounded text-[11px] text-neutral-300">{s}</span>
                        ))}
                      </div>
                    </div>
                  ))}

                  {/* Strengths */}
                  <div className="font-medium text-neutral-400 pt-4 border-b border-neutral-800/50 py-4">Strengths</div>
                  {comparing.map(c => (
                    <div key={c.id} className="border-b border-neutral-800/50 py-4 text-sm">
                      <ul className="list-disc list-inside space-y-1 text-green-400/80">
                        {c.strengths.slice(0, 3).map((s:string, i:number) => <li key={i} className="text-xs truncate" title={s}>{s}</li>)}
                      </ul>
                    </div>
                  ))}
                  
                  {/* Red Flags */}
                  <div className="font-medium text-neutral-400 pt-4 py-4">Concerns</div>
                  {comparing.map(c => (
                    <div key={c.id} className="py-4 text-sm">
                      <ul className="list-disc list-inside space-y-1 text-red-400/80">
                        {c.redFlags.slice(0, 2).map((f:string, i:number) => <li key={i} className="text-xs truncate" title={f}>{f}</li>)}
                      </ul>
                    </div>
                  ))}

                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* Voice Assistant / Interview Chat Overlay */}
      <AnimatePresence>
        {selectedCandidate && (
          <ChatInterface 
            candidates={selectedCandidate === 'all' ? filteredCandidates : [selectedCandidate]} 
            onClose={() => setSelectedCandidate(null)} 
          />
        )}
      </AnimatePresence>

    </div>
  );
}
