// FactFlow Frontend - app.js
const API_URL = 'http://localhost:8000';

// State management
let isAnalyzing = false;
let currentResults = null;

// DOM Elements
const urlInput = document.getElementById('urlInput');
const textInput = document.getElementById('textInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const loadingSection = document.getElementById('loading');
const resultsSection = document.getElementById('results');
const truthScoreElement = document.getElementById('truthScore');
const claimsContainer = document.getElementById('claimsContainer');
const explanationElement = document.getElementById('explanation');
const sourcesContainer = document.getElementById('sourcesContainer');
const totalAnalyzedElement = document.getElementById('totalAnalyzed');
const claimsCheckedElement = document.getElementById('claimsChecked');

// Agent animation elements
const agent1 = document.getElementById('agent1');
const agent2 = document.getElementById('agent2');
const agent3 = document.getElementById('agent3');
const agent4 = document.getElementById('agent4');

// Event Listeners
analyzeBtn.addEventListener('click', analyzeContent);

// Allow Enter key in URL input
urlInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        analyzeContent();
    }
});

// Main analysis function
async function analyzeContent() {
    const url = urlInput.value.trim();
    const text = textInput.value.trim();

    // Validation
    if (!url && !text) {
        showError('Please enter a URL or paste article text');
        return;
    }

    if (url && !isValidUrl(url)) {
        showError('Please enter a valid URL (must start with http:// or https://)');
        return;
    }

    if (isAnalyzing) {
        return;
    }

    try {
        isAnalyzing = true;
        showLoading();
        animateAgents();

        // Call API
        const response = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                url: url || 'https://example.com',
                text: text
            })
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        const data = await response.json();
        currentResults = data;
        
        // Wait for animations to complete
        await new Promise(resolve => setTimeout(resolve, 4000));
        
        displayResults(data);
        updateStats();

    } catch (error) {
        console.error('Analysis error:', error);
        hideLoading();
        showError('Analysis failed. Please make sure the backend is running on http://localhost:8000');
    } finally {
        isAnalyzing = false;
    }
}

// Show loading state
function showLoading() {
    analyzeBtn.disabled = true;
    analyzeBtn.textContent = '🔄 Analyzing...';
    resultsSection.classList.remove('show');
    loadingSection.classList.add('show');
    
    // Reset agent states
    [agent1, agent2, agent3, agent4].forEach(agent => {
        agent.classList.remove('active');
    });
}

// Hide loading state
function hideLoading() {
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = '🔍 Analyze with AI Agents';
    loadingSection.classList.remove('show');
}

// Animate agents sequentially
function animateAgents() {
    const agents = [agent1, agent2, agent3, agent4];
    const delays = [500, 1500, 2500, 3500];
    
    agents.forEach((agent, index) => {
        setTimeout(() => {
            agent.classList.add('active');
            
            // Add pulse effect
            agent.style.animation = 'pulse 0.5s ease-in-out';
            setTimeout(() => {
                agent.style.animation = '';
            }, 500);
        }, delays[index]);
    });
}

// Display analysis results
function displayResults(data) {
    hideLoading();
    resultsSection.classList.add('show');
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    
    // Truth Score
    displayTruthScore(data.truth_score);
    
    // Claims
    displayClaims(data.claims, data.verification);
    
    // Explanation
    displayExplanation(data.explanation);
    
    // Sources
    displaySources(data.sources || []);
}

// Display truth score with color coding
function displayTruthScore(score) {
    truthScoreElement.textContent = score;
    
    const scoreColor = getScoreColor(score);
    const meterCircle = truthScoreElement.closest('.meter-circle');
    
    // Animate the score
    let currentScore = 0;
    const increment = score / 30;
    const interval = setInterval(() => {
        currentScore += increment;
        if (currentScore >= score) {
            currentScore = score;
            clearInterval(interval);
        }
        truthScoreElement.textContent = Math.round(currentScore);
    }, 50);
    
    // Update color
    meterCircle.style.background = `linear-gradient(135deg, ${scoreColor} 0%, ${getDarkerColor(scoreColor)} 100%)`;
}

// Display claims
function displayClaims(claims, verification) {
    if (!claims || claims.length === 0) {
        claimsContainer.innerHTML = '<p class="no-data">No claims detected</p>';
        return;
    }
    
    const claimsHTML = claims.map((claim, index) => {
        const verificationResult = verification?.results?.find(r => 
            r.claim === claim.text || index === verification.results.indexOf(r)
        );
        
        return `
            <div class="claim-card" style="animation-delay: ${index * 0.1}s">
                <div class="claim-text">${escapeHtml(claim.text)}</div>
                <div class="claim-meta">
                    <span class="badge badge-category">${escapeHtml(claim.category)}</span>
                    ${verificationResult ? getVerificationBadge(verificationResult.verdict) : ''}
                    <span class="badge badge-confidence">
                        ${Math.round(claim.confidence * 100)}% confidence
                    </span>
                </div>
            </div>
        `;
    }).join('');
    
    claimsContainer.innerHTML = claimsHTML;
}

// Display explanation
function displayExplanation(explanation) {
    if (!explanation) {
        explanationElement.textContent = 'No explanation available.';
        return;
    }
    
    // Animate text appearing
    explanationElement.textContent = '';
    let index = 0;
    const speed = 20;
    
    function typeWriter() {
        if (index < explanation.length) {
            explanationElement.textContent += explanation.charAt(index);
            index++;
            setTimeout(typeWriter, speed);
        }
    }
    
    typeWriter();
}

// Display sources
function displaySources(sources) {
    if (!sources || sources.length === 0) {
        sourcesContainer.innerHTML = '<p class="no-data">No sources available</p>';
        return;
    }
    
    const sourcesHTML = sources.map((source, index) => `
        <div class="source-card" style="animation-delay: ${index * 0.1}s">
            <div class="source-name">${escapeHtml(source.source || 'Unknown Source')}</div>
            <div class="source-verdict ${getVerdictClass(source.verdict || source.status)}">
                ${escapeHtml(source.verdict || source.status || 'Checked')}
            </div>
        </div>
    `).join('');
    
    sourcesContainer.innerHTML = sourcesHTML;
}

// Get verification badge HTML
function getVerificationBadge(verdict) {
    const badges = {
        'verified': '<span class="badge badge-verified">✓ Verified</span>',
        'mostly_true': '<span class="badge badge-verified">Mostly True</span>',
        'true': '<span class="badge badge-verified">✓ True</span>',
        'false': '<span class="badge badge-false">✗ False</span>',
        'mostly_false': '<span class="badge badge-false">Mostly False</span>',
        'disputed': '<span class="badge badge-disputed">⚠ Disputed</span>',
        'mixed': '<span class="badge badge-disputed">Mixed</span>',
        'unverified': '<span class="badge badge-disputed">Unverified</span>'
    };
    
    return badges[verdict?.toLowerCase()] || '<span class="badge badge-disputed">Unknown</span>';
}

// Get verdict class for styling
function getVerdictClass(verdict) {
    const lowerVerdict = (verdict || '').toLowerCase();
    if (lowerVerdict.includes('verified') || lowerVerdict.includes('true') || lowerVerdict.includes('confirmed')) {
        return 'verdict-verified';
    } else if (lowerVerdict.includes('false')) {
        return 'verdict-false';
    }
    return 'verdict-disputed';
}

// Get color based on truth score
function getScoreColor(score) {
    if (score >= 70) return '#10b981'; // Green
    if (score >= 40) return '#f59e0b'; // Orange
    return '#ef4444'; // Red
}

// Get darker shade of color
function getDarkerColor(color) {
    const colors = {
        '#10b981': '#059669',
        '#f59e0b': '#d97706',
        '#ef4444': '#dc2626'
    };
    return colors[color] || color;
}

// Update statistics
function updateStats() {
    const currentTotal = parseInt(totalAnalyzedElement.textContent.replace(/,/g, '')) || 1247;
    const currentClaims = parseInt(claimsCheckedElement.textContent.replace(/,/g, '')) || 4891;
    
    const newTotal = currentTotal + 1;
    const newClaims = currentClaims + (currentResults?.claims?.length || 3);
    
    animateNumber(totalAnalyzedElement, currentTotal, newTotal);
    animateNumber(claimsCheckedElement, currentClaims, newClaims);
    
    // Store in localStorage
    try {
        localStorage.setItem('factflow_total', newTotal.toString());
        localStorage.setItem('factflow_claims', newClaims.toString());
    } catch (e) {
        // Ignore localStorage errors
    }
}

// Animate number counting
function animateNumber(element, start, end) {
    const duration = 1000;
    const steps = 30;
    const increment = (end - start) / steps;
    let current = start;
    let step = 0;
    
    const interval = setInterval(() => {
        current += increment;
        step++;
        
        if (step >= steps) {
            element.textContent = end.toLocaleString();
            clearInterval(interval);
        } else {
            element.textContent = Math.round(current).toLocaleString();
        }
    }, duration / steps);
}

// Validate URL
function isValidUrl(string) {
    try {
        const url = new URL(string);
        return url.protocol === 'http:' || url.protocol === 'https:';
    } catch (_) {
        return false;
    }
}

// Show error message
function showError(message) {
    alert(message);
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Load saved stats on page load
window.addEventListener('DOMContentLoaded', () => {
    try {
        const savedTotal = localStorage.getItem('factflow_total');
        const savedClaims = localStorage.getItem('factflow_claims');
        
        if (savedTotal) {
            totalAnalyzedElement.textContent = parseInt(savedTotal).toLocaleString();
        }
        if (savedClaims) {
            claimsCheckedElement.textContent = parseInt(savedClaims).toLocaleString();
        }
    } catch (e) {
        // Ignore localStorage errors
    }
    
    // Add sample URLs for quick testing
    addQuickTestButtons();
});

// Add quick test buttons for demo
function addQuickTestButtons() {
    const sampleUrls = [
        { label: 'Test: Health News', url: 'https://www.bbc.com/news/health' },
        { label: 'Test: Science', url: 'https://www.bbc.com/news/science-environment' },
        { label: 'Test: Wikipedia', url: 'https://en.wikipedia.org/wiki/Artificial_intelligence' }
    ];
    
    const quickTestDiv = document.createElement('div');
    quickTestDiv.className = 'quick-test';
    quickTestDiv.innerHTML = '<p style="font-size: 14px; color: #6b7280; margin-bottom: 10px;">Quick Test:</p>';
    
    sampleUrls.forEach(sample => {
        const btn = document.createElement('button');
        btn.textContent = sample.label;
        btn.className = 'quick-test-btn';
        btn.onclick = () => {
            urlInput.value = sample.url;
            textInput.value = '';
        };
        quickTestDiv.appendChild(btn);
    });
    
    // Insert after URL input
    urlInput.parentElement.insertAdjacentElement('afterend', quickTestDiv);
}

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + Enter to analyze
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        if (!isAnalyzing) {
            analyzeContent();
        }
    }
    
    // Escape to clear
    if (e.key === 'Escape') {
        urlInput.value = '';
        textInput.value = '';
        resultsSection.classList.remove('show');
    }
});

// Add pulse animation keyframes
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.1); }
    }
`;
document.head.appendChild(style);

console.log('✅ FactFlow Frontend Loaded - Truth, with a Human Touch');