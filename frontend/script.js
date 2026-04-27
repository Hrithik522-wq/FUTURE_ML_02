// Initialize Lucide Icons
lucide.createIcons();

// Elements
const analyzeBtn = document.getElementById('analyze-btn');
const subjectInput = document.getElementById('subject');
const descInput = document.getElementById('description');
const loader = document.getElementById('loader');
const resultCard = document.getElementById('result-card');
const btnContent = analyzeBtn.querySelector('span');
const btnIcon = analyzeBtn.querySelector('svg');

function setLoadingState(isLoading) {
    loader.style.display = isLoading ? 'block' : 'none';
    btnContent.style.opacity = isLoading ? '0' : '1';
    btnIcon.style.opacity = isLoading ? '0' : '1';
    analyzeBtn.disabled = isLoading;
}

// Entrance Animations
gsap.from('#header', { opacity: 0, y: -30, duration: 1, ease: 'power4.out' });
gsap.from('#input-card', { opacity: 0, x: -50, duration: 0.8, delay: 0.3, ease: 'power3.out' });
gsap.from('.stat-card', { opacity: 0, y: 30, duration: 0.6, stagger: 0.1, delay: 0.6, ease: 'back.out(1.7)' });

// Load Metrics
async function loadMetrics() {
    try {
        const response = await fetch('/api/metrics');
        if (!response.ok) throw new Error('Network response was not ok');
        const data = await response.json();
        
        if (data.category && data.category.accuracy) {
            document.getElementById('cat-acc').innerText = (data.category.accuracy * 100).toFixed(1) + '%';
            const resConf = document.getElementById('res-conf');
            if (resConf) resConf.innerText = (data.category.accuracy * 100).toFixed(1) + '%';
        }
        if (data.priority && data.priority.accuracy) {
            document.getElementById('prio-acc').innerText = (data.priority.accuracy * 100).toFixed(1) + '%';
        }
    } catch (error) {
        console.error('Error fetching metrics:', error);
    }
}

loadMetrics();

// Analyze Ticket
analyzeBtn.addEventListener('click', async () => {
    const subject = subjectInput.value.trim();
    const description = descInput.value.trim();

    if (!subject || !description) {
        gsap.to('#input-card', { x: [-10, 10, -10, 10, 0], duration: 0.4 });
        return;
    }

    setLoadingState(true);

    try {
        console.log('Sending prediction request...', { subject, description });
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 15000);
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ subject, description }),
            signal: controller.signal
        });
        clearTimeout(timeoutId);

        let data = null;
        try {
            data = await response.json();
        } catch {
            throw new Error('Invalid server response');
        }
        if (!response.ok) {
            console.error('Server error:', data);
            throw new Error((data && (data.detail || data.error)) || 'Prediction failed');
        }

        console.log('Prediction result:', data);

        // Update Results
        const category = (data.category || '').toString().replace(/^Category:\s*/i, '').trim() || 'General Query';
        const priority = (data.priority || '').toString().replace(/^Priority Level:\s*/i, '').trim() || 'Medium';
        document.getElementById('res-category').innerText = category;
        document.getElementById('res-priority').innerText = priority;
        document.getElementById('res-method').innerText = `Engine: ${data.method}`;
        document.getElementById('res-subject').innerText = data.problem_type || "Analyzed Topic";

        // Color priority
        const prioEl = document.getElementById('res-priority');
        prioEl.className = 'metric-value'; // Reset
        prioEl.classList.add(`prio-${priority.toLowerCase()}`);

        // Reveal Result
        resultCard.classList.remove('hidden');
        gsap.fromTo('#result-card', 
            { opacity: 0, x: 50, scale: 0.95 },
            { opacity: 1, x: 0, scale: 1, duration: 0.6, ease: 'elastic.out(1, 0.75)' }
        );

    } catch (error) {
        console.error('Analysis error:', error);
        const message = error?.name === 'AbortError'
            ? 'Request timed out. Please try again.'
            : (error?.message || 'Unknown error');
        alert(`Analysis Error: ${message}`);
    } finally {
        setLoadingState(false);
    }
});

// Simple Hover Animation for input card
subjectInput.addEventListener('focus', () => {
    gsap.to('#input-card', { borderColor: 'rgba(0, 242, 254, 0.5)', duration: 0.3 });
});
subjectInput.addEventListener('blur', () => {
    gsap.to('#input-card', { borderColor: 'rgba(255, 255, 255, 0.1)', duration: 0.3 });
});
descInput.addEventListener('focus', () => {
    gsap.to('#input-card', { borderColor: 'rgba(0, 242, 254, 0.5)', duration: 0.3 });
});
descInput.addEventListener('blur', () => {
    gsap.to('#input-card', { borderColor: 'rgba(255, 255, 255, 0.1)', duration: 0.3 });
});
