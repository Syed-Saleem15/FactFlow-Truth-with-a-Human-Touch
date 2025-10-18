const API_URL = 'http://localhost:8000'; // Change to your deployed API

document.getElementById('analyzeBtn').addEventListener('click', analyzeCurrentPage);

async function analyzeCurrentPage() {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    showLoading();
    
    try {
        // Extract text from current page
        const [{ result }] = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            function: extractPageContent
        });
        
        // Call API
        const response = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url: tab.url,
                text: result.text
            })
        });
        
        if (!response.ok) throw new Error('API error');
        
        const data = await response.json();
        displayResults(data);
        updateStats();
        
    } catch (error) {
        console.error('Analysis error:', error);
        showError('Unable to analyze this page. Please try again.');
    }
}

function extractPageContent() {
    // Extract main content from page
    const article = document.querySelector('article') || document.querySelector('main') || document.body;
    const text = article.innerText.substring(0, 5000); // Limit text
    const title = document.title;
    
    return { text, title };
}

function showLoading() {
    document.getElementById('results').classList.add('hidden');
    document.getElementById('loading').classList.remove('hidden');
    
    // Animate agents
    const agents = ['agent1', 'agent2', 'agent3', 'agent4'];
    agents.forEach((agentId, index) => {
        setTimeout(() => {
            document.getElementById(agentId).classList.add('active');
        }, index * 1000);
    });
}

function displayResults(data) {
    document.getElementById('loading').classList.add('hidden');
    document.getElementById('results').classList.remove('hidden');
    
    // Truth score
    const score = data.truth_score;
    document.getElementById('scoreValue').textContent = score;
    document.getElementById('scoreValue').style.color = getScoreColor(score);
    
    // Claims
    const claimsList = document.getElementById('claimsList');
    claimsList.innerHTML = data.claims.map(claim => `
        <div class="claim-item">
            <div class="claim-text">${claim.text}</div>
            <div class="claim-category">${claim.category}</div>
        </div>
    `).join('');
    
    // Explanation
    document.getElementById('explanation').textContent = data.explanation;
    
    // Sources
    const sourcesList = document.getElementById('sourcesList');
    sourcesList.innerHTML = data.sources.map(source => `
        <div class="source-item">
            <div class="source-name">${source.source}</div>
            <div class="source-verdict">${source.verdict || source.status}</div>
        </div>
    `).join('');
}

function getScoreColor(score) {
    if (score >= 70) return '#10b981';
    if (score >= 40) return '#f59e0b';
    return '#ef4444';
}

function showError(message) {
    document.getElementById('loading').classList.add('hidden');
    alert(message);
}

function updateStats() {
    chrome.storage.local.get(['totalAnalyzed', 'claimsChecked'], (result) => {
        const total = (result.totalAnalyzed || 0) + 1;
        const claims = (result.claimsChecked || 0) + 3; // Average claims per page
        
        chrome.storage.local.set({ 
            totalAnalyzed: total,
            claimsChecked: claims
        });
        
        document.getElementById('totalAnalyzed').textContent = total;
        document.getElementById('claimsChecked').textContent = claims;
    });
}

// Load stats on popup open
chrome.storage.local.get(['totalAnalyzed', 'claimsChecked'], (result) => {
    document.getElementById('totalAnalyzed').textContent = result.totalAnalyzed || 0;
    document.getElementById('claimsChecked').textContent = result.claimsChecked || 0;
});