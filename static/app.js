/* =====================================================
   ResumeProbe AI – app.js  (Multi-CV Edition)
   ===================================================== */

// ── Theme ────────────────────────────────────────────────────────
const root        = document.documentElement;
const themeToggle = document.getElementById('themeToggle');
const themeIcon   = themeToggle.querySelector('i');

function applyTheme(theme) {
    root.classList.toggle('light', theme === 'light');
    themeIcon.className = theme === 'light' ? 'fas fa-sun' : 'fas fa-moon';
}
applyTheme(localStorage.theme || 'dark');
themeToggle.addEventListener('click', () => {
    const next = root.classList.contains('light') ? 'dark' : 'light';
    localStorage.theme = next;
    applyTheme(next);
});

// ── Upload UI ─────────────────────────────────────────────────────
const dropZone        = document.getElementById('dropZone');
const resumeFile      = document.getElementById('resumeFile');
const dropContent     = document.getElementById('dropContent');
const dropSelected    = document.getElementById('dropSelected');
const fileNameDisplay = document.getElementById('fileNameDisplay');
const analyzeBtn      = document.getElementById('analyzeBtn');
const analyzeBtnText  = document.getElementById('analyzeBtnText');
const analyzeBtnLoad  = document.getElementById('analyzeBtnLoading');

['dragenter','dragover'].forEach(e => dropZone.addEventListener(e, ev => {
    ev.preventDefault(); dropZone.classList.add('highlight');
}));
['dragleave','drop'].forEach(e => dropZone.addEventListener(e, ev => {
    ev.preventDefault(); dropZone.classList.remove('highlight');
}));
dropZone.addEventListener('drop', ev => {
    const files = ev.dataTransfer.files;
    if (files.length) setFiles(files);
});
resumeFile.addEventListener('change', () => {
    if (resumeFile.files.length) setFiles(resumeFile.files);
});

function setFiles(files) {
    fileNameDisplay.textContent = `${files.length} file(s) selected`;
    dropContent.classList.add('hidden');
    dropSelected.classList.remove('hidden');
    dropZone.classList.add('highlight');
}

// ── Global State ──────────────────────────────────────────────────
let allCandidatesData    = [];   // All parsed CV data objects
let chatContextCandidates= [];   // Which candidates are active in chat
let chatHistory          = [];
let currentJobDescription= null;

// ── Analyse Button ────────────────────────────────────────────────
analyzeBtn.addEventListener('click', async () => {
    const files = resumeFile.files;
    if (!files.length) { shakeElement(dropZone); return; }

    analyzeBtnText.classList.add('hidden');
    analyzeBtnLoad.classList.remove('hidden');
    analyzeBtn.disabled = true;

    allCandidatesData = [];
    const jd = document.getElementById('jobDescription').value.trim();
    if (jd) currentJobDescription = jd;

    try {
        // Send all files in a single multipart request
        const formData = new FormData();
        Array.from(files).forEach(f => formData.append('files', f));
        if (jd) formData.append('job_description', jd);

        const res  = await fetch('/api/upload/multiple', { method: 'POST', body: formData });
        const data = await res.json();

        if (res.ok && data.results && data.results.length > 0) {
            allCandidatesData = data.results.map(r => r.analysis);
            showCandidatesGrid(allCandidatesData);
        } else {
            throw new Error('Failed to process the uploaded files.');
        }
    } catch (err) {
        // Fallback: try individual upload if multiple endpoint fails
        try {
            for (let i = 0; i < files.length; i++) {
                const fd = new FormData();
                fd.append('file', files[i]);
                if (jd) fd.append('job_description', jd);
                const r = await fetch('/api/upload', { method: 'POST', body: fd });
                const d = await r.json();
                if (r.ok && d.analysis) allCandidatesData.push(d.analysis);
            }
            if (allCandidatesData.length > 0) {
                showCandidatesGrid(allCandidatesData);
            } else {
                throw new Error('No CVs could be processed.');
            }
        } catch (e2) {
            alert('❌ Error: ' + e2.message);
        }
    } finally {
        analyzeBtnText.classList.remove('hidden');
        analyzeBtnLoad.classList.add('hidden');
        analyzeBtn.disabled = false;
    }
});

function shakeElement(el) {
    el.style.animation = 'none'; el.offsetHeight;
    el.style.animation = 'shake 0.4s ease';
    el.addEventListener('animationend', () => el.style.animation = '', { once: true });
}

// ── Candidates Grid ───────────────────────────────────────────────
function showCandidatesGrid(candidates) {
    document.getElementById('uploadSection').classList.add('hidden');
    const section = document.getElementById('candidatesSection');
    section.classList.remove('hidden');
    document.getElementById('newAnalysisBtn').style.display = 'flex';

    document.getElementById('candidateCount').textContent = `${candidates.length} candidate${candidates.length !== 1 ? 's' : ''}`;

    const grid = document.getElementById('candidatesGrid');
    grid.innerHTML = '';

    candidates.forEach((cand, idx) => {
        const name      = cand.candidate_name || 'Unknown';
        const score     = cand.ats_score || 0;
        const scoreColor= score >= 80 ? '#4ade80' : score >= 60 ? '#facc15' : '#f87171';
        const avatarUrl = `https://api.dicebear.com/7.x/avataaars/svg?seed=${encodeURIComponent(name)}&backgroundColor=b6e3f4`;
        const skills    = (cand.skills || []).slice(0, 5);

        const card = document.createElement('div');
        card.className = 'cand-card';
        card.innerHTML = `
            <div class="cand-card-top">
                <img class="cand-avatar" src="${avatarUrl}" alt="${escapeHtml(name)}">
                <div>
                    <div class="cand-name">${escapeHtml(name)}</div>
                    <div class="cand-age">Age: ${cand.age || 'Unknown'} · ${cand.email ? escapeHtml(cand.email) : 'No email'}</div>
                </div>
            </div>
            <div class="cand-ats">
                <span class="ats-label"><i class="fas fa-gauge-high"></i> ATS Score</span>
                <span class="ats-score-val" style="color:${scoreColor}">${score}</span>
            </div>
            <div class="cand-skills">
                ${skills.map(s => `<span class="cand-skill">${escapeHtml(s)}</span>`).join('')}
                ${cand.skills && cand.skills.length > 5 ? `<span class="cand-skill">+${cand.skills.length - 5}</span>` : ''}
            </div>
            <div class="cand-card-actions">
                <button class="btn-details" data-idx="${idx}"><i class="fas fa-id-card"></i> Details</button>
                <button class="btn-interview" data-idx="${idx}"><i class="fas fa-microphone"></i> AI Interview</button>
            </div>
        `;

        card.querySelector('.btn-details').addEventListener('click', e => {
            e.stopPropagation();
            openDetailSidebar(allCandidatesData[idx]);
        });
        card.querySelector('.btn-interview').addEventListener('click', e => {
            e.stopPropagation();
            openChatWith([allCandidatesData[idx]]);
        });

        grid.appendChild(card);
    });
}

// ── Detail Sidebar ────────────────────────────────────────────────
function openDetailSidebar(d) {
    const name = d.candidate_name || 'Unknown';
    document.getElementById('detailCandidateName').textContent = name;

    const score     = d.ats_score || 0;
    const scoreColor= score >= 80 ? '#4ade80' : score >= 60 ? '#facc15' : '#f87171';

    document.getElementById('detailBody').innerHTML = `
        <div style="display:flex; align-items:center; gap:1rem; margin-bottom:1.5rem;">
            <img src="https://api.dicebear.com/7.x/avataaars/svg?seed=${encodeURIComponent(name)}&backgroundColor=b6e3f4" style="width:72px;height:72px;border-radius:50%;border:2px solid var(--border);background:#fff;">
            <div>
                <div style="font-size:1.1rem;font-weight:700;">${escapeHtml(name)}</div>
                <div style="font-size:0.78rem;color:var(--text-muted);margin-top:2px;">Age: ${d.age || 'Unknown'}</div>
                <div style="font-size:0.78rem;color:var(--text-muted);">${d.email || ''}</div>
                <div style="font-size:0.78rem;color:var(--text-muted);">${d.phone || ''}</div>
            </div>
        </div>

        <div class="detail-section">
            <div class="detail-section-title"><i class="fas fa-gauge-high"></i> ATS Score</div>
            <div style="font-size:2rem;font-weight:900;color:${scoreColor}">${score} <span style="font-size:1rem;font-weight:500;color:var(--text-muted);">/ 100</span></div>
            ${d.jd_match_score != null ? `<div style="margin-top:0.5rem;font-size:0.8rem;">JD Match: <strong>${d.jd_match_score}%</strong></div>` : ''}
        </div>

        <div class="detail-section">
            <div class="detail-section-title"><i class="fas fa-code"></i> Skills</div>
            <div style="display:flex;flex-wrap:wrap;gap:6px;">
                ${(d.skills || []).map(s => `<span class="skill-tag">${escapeHtml(s)}</span>`).join('')}
            </div>
        </div>

        <div class="detail-section">
            <div class="detail-section-title"><i class="fas fa-graduation-cap"></i> Education</div>
            <ul class="plain-list">${(d.education || ['Not detected']).map(e => `<li>${escapeHtml(e)}</li>`).join('')}</ul>
        </div>

        <div class="detail-section">
            <div class="detail-section-title"><i class="fas fa-briefcase"></i> Experience</div>
            <ul class="plain-list">${(d.job_titles || ['Not detected']).map(e => `<li>${escapeHtml(e)}</li>`).join('')}</ul>
        </div>

        <div class="detail-section">
            <div class="detail-section-title text-green"><i class="fas fa-circle-check"></i> Strengths</div>
            <ul class="plain-list green-bullets">${(d.strengths || ['None identified']).map(s => `<li>${escapeHtml(s)}</li>`).join('')}</ul>
        </div>

        <div class="detail-section">
            <div class="detail-section-title text-red"><i class="fas fa-triangle-exclamation"></i> Red Flags</div>
            <ul class="plain-list red-bullets">${(d.red_flags || ['None found']).map(s => `<li>${escapeHtml(s)}</li>`).join('')}</ul>
        </div>

        ${d.summary ? `<div class="detail-section"><div class="detail-section-title"><i class="fas fa-align-left"></i> Summary</div><p style="font-size:0.84rem;line-height:1.6;color:var(--text-secondary);">${escapeHtml(d.summary)}</p></div>` : ''}
    `;

    document.getElementById('detailOverlay').classList.add('open');
}

document.getElementById('closeDetailBtn').addEventListener('click', () => {
    document.getElementById('detailOverlay').classList.remove('open');
});
document.getElementById('detailOverlay').addEventListener('click', e => {
    if (e.target === document.getElementById('detailOverlay'))
        document.getElementById('detailOverlay').classList.remove('open');
});

// ── Chat Overlay ──────────────────────────────────────────────────
function openChatWith(candidates) {
    chatContextCandidates = candidates;
    chatHistory = [];

    const isMulti = candidates.length > 1;

    // Build avatar stack
    const stack = document.getElementById('chatAvatarStack');
    stack.innerHTML = '';
    candidates.slice(0, 4).forEach(c => {
        const img = document.createElement('img');
        img.className = 'avatar-stack-img';
        img.src = `https://api.dicebear.com/7.x/avataaars/svg?seed=${encodeURIComponent(c.candidate_name || 'U')}&backgroundColor=b6e3f4`;
        img.alt = c.candidate_name || 'Candidate';
        stack.appendChild(img);
    });
    if (candidates.length > 4) {
        const more = document.createElement('div');
        more.className = 'avatar-stack-more';
        more.textContent = `+${candidates.length - 4}`;
        stack.appendChild(more);
    }

    document.getElementById('chatContextTitle').textContent = isMulti
        ? `Multi-Candidate Analysis`
        : (candidates[0].candidate_name || 'Candidate Interview');
    document.getElementById('chatContextSub').textContent = isMulti
        ? `${candidates.length} Profiles Active`
        : 'Candidate Interview';

    // Clear messages
    const area = document.getElementById('chatMessagesArea');
    area.innerHTML = '';
    chatHistory = [];

    const greeting = isMulti
        ? `👋 I've loaded **${candidates.length} candidate profiles**. Ask me anything — compare them, rank them by ATS score, list shared skills, or interview any of them!\n\nCandidates loaded: ${candidates.map(c => `**${c.candidate_name}**`).join(', ')}`
        : `👋 Analysis complete for **${candidates[0].candidate_name}**!\n\nI can help you explore their skills, experience, ATS score, generate interview questions, or make a hiring decision. Type or use your voice!`;

    appendBotMsg(greeting);
    document.getElementById('chatOverlay').classList.add('open');
    document.getElementById('chatInput').focus();
}

document.getElementById('closeChatBtn').addEventListener('click', () => {
    document.getElementById('chatOverlay').classList.remove('open');
    window.speechSynthesis?.cancel();
});
document.getElementById('chatOverlay').addEventListener('click', e => {
    if (e.target === document.getElementById('chatOverlay')) {
        document.getElementById('chatOverlay').classList.remove('open');
        window.speechSynthesis?.cancel();
    }
});

// Chat All button
document.getElementById('chatAllBtn').addEventListener('click', () => {
    openChatWith(allCandidatesData);
});

// Quick pills
document.getElementById('chatQuickPills').addEventListener('click', e => {
    const pill = e.target.closest('[data-msg]');
    if (pill) sendChatMessage(pill.dataset.msg);
});

// ── Chat Logic ────────────────────────────────────────────────────
function appendBotMsg(content) {
    const area = document.getElementById('chatMessagesArea');
    const wrap = document.createElement('div');
    wrap.className = 'cmsg';
    wrap.innerHTML = `
        <div class="cmsg-icon bot"><i class="fas fa-robot"></i></div>
        <div class="cmsg-bubble bot">${formatMarkdown(content)}</div>
    `;
    area.appendChild(wrap);
    area.scrollTop = area.scrollHeight;
    chatHistory.push({ role: 'model', content });

    // TTS
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const plain = content.replace(/[*#_`]/g, '').replace(/<[^>]+>/g, '');
        const utt = new SpeechSynthesisUtterance(plain.slice(0, 400));
        utt.lang = 'en-US'; utt.rate = 1.05;
        window.speechSynthesis.speak(utt);
    }
    return wrap;
}

function appendUserMsg(content) {
    const area = document.getElementById('chatMessagesArea');
    const wrap = document.createElement('div');
    wrap.className = 'cmsg user';
    wrap.innerHTML = `
        <div class="cmsg-icon user"><i class="fas fa-user"></i></div>
        <div class="cmsg-bubble user">${escapeHtml(content)}</div>
    `;
    area.appendChild(wrap);
    area.scrollTop = area.scrollHeight;
    chatHistory.push({ role: 'user', content });
}

function showTyping() {
    const area = document.getElementById('chatMessagesArea');
    const wrap = document.createElement('div');
    wrap.className = 'cmsg';
    wrap.id = 'typingIndicator';
    wrap.innerHTML = `
        <div class="cmsg-icon bot"><i class="fas fa-robot"></i></div>
        <div class="cmsg-bubble bot"><div class="typing-dots"><span></span><span></span><span></span></div></div>
    `;
    area.appendChild(wrap);
    area.scrollTop = area.scrollHeight;
    return wrap;
}

async function sendChatMessage(msg) {
    if (!msg.trim()) return;
    appendUserMsg(msg);
    document.getElementById('chatInput').value = '';
    document.getElementById('sendBtn').disabled = true;
    const typing = showTyping();

    try {
        // Detect if candidate names are mentioned in the message
        const mentionedCandidates = detectMentionedCandidates(msg, chatContextCandidates);
        
        // Use filtered candidates if names mentioned, otherwise use all
        const candidatesToSend = mentionedCandidates.length > 0 
            ? mentionedCandidates 
            : chatContextCandidates;

        const res  = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: msg,
                history: chatHistory.slice(-12),
                resume_data: candidatesToSend.length === 1
                    ? candidatesToSend[0]
                    : candidatesToSend,
                job_description: currentJobDescription
            })
        });
        const data = await res.json();
        typing.remove();
        if (!res.ok) throw new Error(data.detail || 'Chat error');
        appendBotMsg(data.response);
    } catch (err) {
        typing.remove();
        let errorMsg = 'An unknown error occurred';
        if (err.message) {
            errorMsg = err.message;
        } else if (typeof err === 'object') {
            errorMsg = JSON.stringify(err);
        } else {
            errorMsg = String(err);
        }
        appendBotMsg(`⚠️ Error: ${errorMsg}`);
    } finally {
        document.getElementById('sendBtn').disabled = false;
        document.getElementById('chatInput').focus();
    }
}

function detectMentionedCandidates(message, candidates) {
    if (!candidates || candidates.length === 0) return [];
    
    const lowerMessage = message.toLowerCase();
    const mentioned = [];
    
    candidates.forEach(cand => {
        const name = (cand.candidate_name || '').toLowerCase();
        // Check if candidate name is mentioned (case-insensitive)
        if (name && lowerMessage.includes(name)) {
            mentioned.push(cand);
        }
    });
    
    return mentioned;
}

document.getElementById('sendBtn').addEventListener('click', () => {
    sendChatMessage(document.getElementById('chatInput').value);
});
document.getElementById('chatInput').addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendChatMessage(e.target.value); }
});

// ── Voice Input ───────────────────────────────────────────────────
const micBtn = document.getElementById('micBtn');
const voiceWave = document.getElementById('voiceWave');
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let silenceTimer = null;
let isListening = false;

if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
        isListening = true;
        micBtn.classList.add('active');
        voiceWave.style.display = 'flex';
        document.getElementById('chatInput').value = '';
        document.getElementById('chatInput').placeholder = 'Listening…';
    };

    recognition.onresult = (event) => {
        let interim = '', final = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
            if (event.results[i].isFinal) final += event.results[i][0].transcript;
            else interim += event.results[i][0].transcript;
        }
        const full = final || interim;
        document.getElementById('chatInput').value = full;

        // Show live bubble
        const area = document.getElementById('chatMessagesArea');
        let liveBubble = document.getElementById('liveBubble');
        if (!liveBubble) {
            const wrap = document.createElement('div');
            wrap.className = 'cmsg user';
            wrap.id = 'liveBubble';
            wrap.innerHTML = `<div class="cmsg-icon user"><i class="fas fa-microphone"></i></div><div class="cmsg-bubble live" id="liveBubbleText"></div>`;
            area.appendChild(wrap);
        }
        document.getElementById('liveBubbleText').textContent = full + '…';
        area.scrollTop = area.scrollHeight;

        // Auto-send after 1.5s silence
        clearTimeout(silenceTimer);
        silenceTimer = setTimeout(() => {
            if (full.trim()) {
                document.getElementById('liveBubble')?.remove();
                recognition.stop();
                sendChatMessage(full);
            }
        }, 1500);
    };

    recognition.onend = () => {
        isListening = false;
        micBtn.classList.remove('active');
        voiceWave.style.display = 'none';
        document.getElementById('chatInput').placeholder = 'Type or speak to analyse CVs…';
        document.getElementById('liveBubble')?.remove();
        clearTimeout(silenceTimer);
    };

    recognition.onerror = (e) => {
        console.error('Speech error:', e.error);
        recognition.stop();
    };

    micBtn.addEventListener('click', () => {
        if (isListening) recognition.stop();
        else recognition.start();
    });
} else {
    micBtn.style.display = 'none';
}

// ── Navigation ────────────────────────────────────────────────────
document.getElementById('newAnalysisBtn').addEventListener('click', () => {
    document.getElementById('candidatesSection').classList.add('hidden');
    document.getElementById('uploadSection').classList.remove('hidden');
    document.getElementById('newAnalysisBtn').style.display = 'none';
    resumeFile.value = '';
    dropContent.classList.remove('hidden');
    dropSelected.classList.add('hidden');
    dropZone.classList.remove('highlight');
    document.getElementById('jobDescription').value = '';
    allCandidatesData = [];
    currentJobDescription = null;
    chatHistory = [];
    window.speechSynthesis?.cancel();
});

document.getElementById('backToUploadBtn').addEventListener('click', () => {
    document.getElementById('newAnalysisBtn').click();
});

// ── Helpers ───────────────────────────────────────────────────────
function escapeHtml(str) {
    return String(str ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

function formatMarkdown(text) {
    return String(text ?? '')
        .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br>');
}
