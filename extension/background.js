// Service worker for background tasks
chrome.runtime.onInstalled.addListener(() => {
    console.log('FactFlow extension installed');
    
    // Initialize storage
    chrome.storage.local.set({
        totalAnalyzed: 0,
        claimsChecked: 0,
        settings: {
            autoAnalyze: false,
            notifications: true
        }
    });
});

// Listen for tab updates
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    if (changeInfo.status === 'complete' && tab.url) {
        // Check if URL is from known misinformation domains
        const suspiciousDomains = ['fake-news-site.com', 'conspiracy-site.com'];
        const url = new URL(tab.url);
        
        if (suspiciousDomains.some(domain => url.hostname.includes(domain))) {
            chrome.action.setBadgeText({ text: '⚠️', tabId: tabId });
            chrome.action.setBadgeBackgroundColor({ color: '#ef4444', tabId: tabId });
        }
    }
});