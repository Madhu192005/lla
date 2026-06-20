document.addEventListener('DOMContentLoaded', () => {
    const logInput = document.getElementById('logInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const welcomeMessage = document.getElementById('welcomeMessage');
    const resultsContent = document.getElementById('resultsContent');
    const loader = document.getElementById('loader');
    const severityBadge = document.getElementById('severityBadge');
    const summaryText = document.getElementById('summaryText');
    const timestampText = document.getElementById('timestampText');
    const chips = document.querySelectorAll('.chip');

    // API Configuration
    const API_BASE = window.location.origin;

    // Typing Effect
    function typeText(element, text, speed = 20) {
        element.innerHTML = '';
        let i = 0;
        return new Promise((resolve) => {
            const interval = setInterval(() => {
                element.innerHTML += text.charAt(i);
                i++;
                if (i >= text.length) {
                    clearInterval(interval);
                    resolve();
                }
            }, speed);
        });
    }

    async function analyzeLog(message) {
        if (!message || message.trim() === '') return;

        // UI State: Loading
        welcomeMessage.classList.add('hidden');
        resultsContent.classList.add('hidden');
        loader.classList.remove('hidden');
        analyzeBtn.disabled = true;

        try {
            const response = await fetch(`${API_BASE}/predict`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message }),
            });

            if (!response.ok) throw new Error('API Error');

            const data = await response.json();

            // UI State: Success
            loader.classList.add('hidden');
            resultsContent.classList.remove('hidden');

            // Update Badge
            severityBadge.className = `severity-badge ${data.severity}`;
            severityBadge.textContent = data.severity;

            // Update Meta
            const now = new Date();
            timestampText.textContent = now.toLocaleTimeString();

            // Type the summary
            await typeText(summaryText, data.summary);

        } catch (error) {
            console.error('Analysis failed:', error);
            loader.classList.add('hidden');
            welcomeMessage.classList.remove('hidden');
            alert('Analysis failed. Ensure the FastAPI server is running on port 8000.');
        } finally {
            analyzeBtn.disabled = false;
        }
    }

    // Event Listeners
    analyzeBtn.addEventListener('click', () => {
        analyzeLog(logInput.value);
    });

    chips.forEach(chip => {
        chip.addEventListener('click', () => {
            logInput.value = chip.getAttribute('data-log');
            analyzeLog(logInput.value);
        });
    });

    // Handle Enter key
    logInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            analyzeLog(logInput.value);
        }
    });
});
