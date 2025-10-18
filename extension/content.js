// Content script - runs on every page
console.log('FactFlow content script loaded');

// Create floating indicator
const indicator = document.createElement('div');
indicator.id = 'factflow-indicator';
indicator.innerHTML = `
    <div class="factflow-badge">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="#6366f1"/>
        </svg>
        <span>FactFlow</span>
    </div>
`;
document.body.appendChild(indicator);

// Detect potential misinformation patterns
let claimCount = 0;
const suspiciousPatterns = [
    /miracle cure/i,
    /doctors hate/i,
    /shocking truth/i,
    /they don't want you to know/i,
    /100% guaranteed/i
];

function scanPage() {
    const text = document.body.innerText;
    const foundPatterns = suspiciousPatterns.filter(pattern => pattern.test(text));
    
    if (foundPatterns.length > 0) {
        claimCount++;
        indicator.classList.add('warning');
        indicator.title = `${foundPatterns.length} suspicious patterns detected`;
    }
}

// Scan page after load
setTimeout(scanPage, 2000);

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'getPageContent') {
        sendResponse({
            text: document.body.innerText.substring(0, 5000),
            title: document.title,
            url: window.location.href
        });
    }
});