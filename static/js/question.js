// ========== 复用历史功能 ========== 
const HISTORY_KEY = 'kg_question_history';
// let historySet = new Set();
let historyMap = new Map();
let conversationHistory = []; // 存储完整的对话历史

const inputWrapper = document.getElementById('input-wrapper');
const questionInput = document.getElementById('question-input');
const chatContainer = document.getElementById('chat-container');

// 初始化历史记录
function initHistory() {
    const saved = localStorage.getItem(HISTORY_KEY);
    if (saved) {
        try {
            const list = JSON.parse(saved);
            list.forEach(item => {
                // historySet.add(item);
                // conversationHistory.push({
                //     id: Date.now() + Math.random(),
                //     question: item,
                //     timestamp: new Date().toISOString()
                // });
                // item 是字符串（旧格式）或对象（新格式）
                const question = typeof item === 'string' ? item : item.question;
                const answer = typeof item === 'string' ? '' : (item.answer || '');
                const id = typeof item === 'string' ? Date.now() + Math.random() : item.id;
                const timestamp = typeof item === 'string' ? new Date().toISOString() : item.timestamp;

                historyMap.set(question, { id, answer, timestamp });
                conversationHistory.push({ id, question, answer, timestamp });
            });
        } catch (e) {
            console.warn('历史记录解析失败', e);
        }
    }
    
    if(conversationHistory.length != 0){
        inputWrapper.classList.remove('centered');
        renderExistingConversations(); // 👈 别忘了加这个！
    }
    renderHistory();
}

function renderExistingConversations() {
    chatContainer.innerHTML = '';
    conversationHistory.forEach(item => {
        // 用户消息
        const userMsg = document.createElement('div');
        userMsg.className = 'message user-message';
        userMsg.textContent = item.question;
        userMsg.setAttribute('data-id', item.id);
        chatContainer.appendChild(userMsg);

        // Bot 消息
        const botMsg = document.createElement('div');
        botMsg.className = 'message bot-message';
        const rawHtml = marked.parse(item.answer || '抱歉，未能获取回答');
        botMsg.innerHTML = rawHtml;
        botMsg.setAttribute('data-id', item.id + '-bot');
        chatContainer.appendChild(botMsg);
    });
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// 渲染历史列表到 DOM
function renderHistory() {
    const container = document.getElementById('history-list');
    container.innerHTML = '';
    // const historyArray = [...historySet].reverse();
    const historyArray = [...historyMap.keys()].reverse();
    
    historyArray.forEach((term, index) => {
        const div = document.createElement('div');
        div.className = 'history-item';
        div.textContent = term;
        div.title = `点击跳转到 "${term}" 的对话`;
        
        // const historyItem = conversationHistory.find(item => item.question === term);
        
        // if (historyItem) {
        //     div.onclick = () => scrollToConversation(historyItem.id, term);
        // }
        // ✅ 直接从 Map 取，不再 find
        const historyItem = historyMap.get(term);
        if (historyItem) {
            div.onclick = () => scrollToConversation(historyItem.id, term);
        }
        
        container.appendChild(div);
    });
}

function addToHistory(term, answer = '') {
    if (!term.trim()) return;
    term = term.trim();

    const id = Date.now() + Math.random();
    const timestamp = new Date().toISOString();

    // 更新 Map 和 conversationHistory
    historyMap.set(term, { id, answer, timestamp });

    // 去重：先移除旧的
    conversationHistory = conversationHistory.filter(item => item.question !== term);
    conversationHistory.push({ id, question: term, answer, timestamp });

    // 限制 20 条
    if (historyMap.size > 20) {
        const firstKey = historyMap.keys().next().value;
        historyMap.delete(firstKey);
        conversationHistory = conversationHistory.filter(item => item.question !== firstKey);
    }

    // ✅ 存完整对象数组（支持 answer）
    localStorage.setItem(HISTORY_KEY, JSON.stringify(conversationHistory));
    renderHistory();
}

// 清空历史
function clearHistory() {
    if (confirm('确定要清空所有问答历史吗？')) {
        historyMap.clear();             // ✅ 清 Map
        conversationHistory = [];       // ✅ 清数组
        localStorage.removeItem(HISTORY_KEY);
        renderHistory();
        chatContainer.innerHTML = '';
        inputWrapper.classList.add('centered');
    }
}

// ========== 问答逻辑 ========== 

questionInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        askQuestion();
    }
});

function askQuestion() {
    inputWrapper.classList.remove('centered');

    const question = questionInput.value.trim();
    if (!question) return;

    // 创建用户消息
    const userMsg = document.createElement('div');
    userMsg.className = 'message user-message';
    userMsg.textContent = question;
    userMsg.setAttribute('data-question', question);
    userMsg.setAttribute('data-id', Date.now() + Math.random());
    chatContainer.appendChild(userMsg);

    // 清空输入框
    questionInput.value = '';

    // 滚动到底部（确保新消息可见）
    chatContainer.scrollTop = chatContainer.scrollHeight;

    // 显示加载提示
    const loadingMsg = document.createElement('div');
    loadingMsg.className = 'message bot-message';
    loadingMsg.textContent = '正在思考中...';
    loadingMsg.setAttribute('data-id', 'loading-' + Date.now());
    chatContainer.appendChild(loadingMsg);
    chatContainer.scrollTop = chatContainer.scrollHeight;

    // 发送请求到后端
    const encodedQuestion = encodeURIComponent(question);
    
    fetch(`/api/ask_question`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({question: question})
    })
    .then(response => response.json())
    .then(data => {
        // 移除加载提示
        const loadingElement = document.querySelector('[data-id="loading-' + loadingMsg.getAttribute('data-id').split('-')[1] + '"]');
        if (loadingElement) {
            chatContainer.removeChild(loadingElement);
        }
        
        const botMsg = document.createElement('div');
        botMsg.className = 'message bot-message';
        // botMsg.textContent = data.answer || '抱歉，未能获取回答';
        // 使用 marked 将 Markdown 转为 HTML
        const rawHtml = marked.parse(data.answer || '抱歉，未能获取回答');
        botMsg.innerHTML = rawHtml; // 👈 关键：用 innerHTML 而不是 textContent

        botMsg.setAttribute('data-answer', data.answer || '抱歉，未能获取回答');
        botMsg.setAttribute('data-id', Date.now() + Math.random());
        chatContainer.appendChild(botMsg);
        
        chatContainer.scrollTop = chatContainer.scrollHeight;
        
        addToHistory(question, data.answer || '抱歉，未能获取回答');
    })
    .catch(err => {
        console.error('Error:', err);
        const loadingElement = document.querySelector('[data-id^="loading-"]');
        if (loadingElement && loadingElement.parentNode === chatContainer) {
            chatContainer.removeChild(loadingElement);
        }
        
        const errorMsg = document.createElement('div');
        errorMsg.className = 'message bot-message';
        errorMsg.textContent = '请求失败，请稍后重试';
        errorMsg.setAttribute('data-id', Date.now() + Math.random());
        chatContainer.appendChild(errorMsg);
        
        chatContainer.scrollTop = chatContainer.scrollHeight;
    });
}

// 滚动到特定对话位置并高亮
function scrollToConversation(historyId, questionText) {
    const userMessages = document.querySelectorAll('.message.user-message');
    
    for (let i = 0; i < userMessages.length; i++) {
        const msg = userMessages[i];
        if (msg.textContent === questionText) {
            msg.scrollIntoView({ 
                behavior: 'smooth', 
                block: 'start',
                inline: 'nearest'
            });
            
            msg.classList.add('highlight-animation');
            
            const nextElement = msg.nextElementSibling;
            if (nextElement && nextElement.classList.contains('bot-message')) {
                nextElement.classList.add('highlight-animation');
            }

            
            setTimeout(() => {
                msg.classList.remove('highlight-animation');
                if (nextElement && nextElement.classList.contains('bot-message')) {
                    nextElement.classList.remove('highlight-animation');
                }
            }, 2000);
            
            return;
        }
    }
    
    alert('未找到对应的对话记录');
}

window.onload = () => {
    initHistory();
};