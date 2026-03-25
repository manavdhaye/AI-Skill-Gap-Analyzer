// Global Chart instances
let progressChartInstance, radarChartInstance, barChartInstance;

// 🔥 Fix Chart.js text colors globally for Dark Theme
Chart.defaults.color = '#cbd5e1';
Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';

// 1. File Upload Interaction
document.getElementById('resume').addEventListener('change', function(e) {
    const fileNameDisplay = document.getElementById('file-name-display');
    if (this.files && this.files.length > 0) {
        fileNameDisplay.innerText = this.files[0].name;
        fileNameDisplay.classList.remove('hidden');
    } else {
        fileNameDisplay.classList.add('hidden');
    }
});

// 2. Reset Button (Go back to landing page)
document.getElementById('reset-btn').addEventListener('click', function() {
    document.getElementById('results-dashboard').classList.add('hidden');
    document.getElementById('input-section').classList.remove('hidden');
    document.getElementById('analyzer-form').reset();
    document.getElementById('file-name-display').classList.add('hidden');
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

// 3. Form Submission API Call
document.getElementById('analyzer-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    // Show Loading state
    document.getElementById('submit-btn').classList.add('hidden');
    document.getElementById('loading').classList.remove('hidden');

    const formData = new FormData(this);

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            populateDashboard(data);
            
            // Hide input, show results
            document.getElementById('input-section').classList.add('hidden');
            const dashboard = document.getElementById('results-dashboard');
            dashboard.classList.remove('hidden');
            window.scrollTo({ top: 0, behavior: 'smooth' });
            
        } else {
            alert("Analysis Error: " + data.error);
        }
    } catch (error) {
        alert("A network error occurred.");
        console.error(error);
    } finally {
        document.getElementById('submit-btn').classList.remove('hidden');
        document.getElementById('loading').classList.add('hidden');
    }
});

function populateDashboard(data) {
    // Top Hero Data
    document.getElementById('overall-score').innerText = data.analytics.overall_score + '%';
    document.getElementById('confidence-score').innerText = data.analytics.confidence_score;
    document.getElementById('alignment-text').innerText = `"${data.analytics.interest_alignment}"`;
    
    // Status Badge Logic
    const levelBadge = document.getElementById('skill-level');
    levelBadge.innerText = data.progress_tracker.level + " Match";
    if(data.analytics.overall_score < 40) levelBadge.className = 'tag tag-danger';
    else if(data.analytics.overall_score < 75) levelBadge.className = 'tag tag-warning';
    else levelBadge.className = 'tag tag-success';

    // Progress Bars
    const pct = data.progress_tracker.completion_percentage;
    document.getElementById('skills-count').innerText = `${data.progress_tracker.current_skills_count} / ${data.progress_tracker.required_skills_count}`;
    
    // Animate widths
    setTimeout(() => {
        document.getElementById('main-progress').style.width = pct + '%';
        document.getElementById('bar-skill').style.width = (data.analytics.score_breakdown.skills_score / 70) * 100 + '%';
        document.getElementById('bar-edu').style.width = (data.analytics.score_breakdown.education_score / 30) * 100 + '%';
        document.getElementById('bar-bonus').style.width = (data.analytics.score_breakdown.achievement_bonus / 15) * 100 + '%';
    }, 100);

    document.getElementById('txt-skill-score').innerText = data.analytics.score_breakdown.skills_score + '/70';
    document.getElementById('txt-edu-score').innerText = data.analytics.score_breakdown.education_score + '/30';
    document.getElementById('txt-bonus-score').innerText = data.analytics.score_breakdown.achievement_bonus + '/15';
    
    document.getElementById('next-milestone').innerText = data.progress_tracker.next_milestone;
    document.getElementById('edu-gap').innerText = data.analytics.education_gap_flag;

    // Skill Tags
    const matchedContainer = document.getElementById('matched-skills');
    const missingContainer = document.getElementById('missing-skills');
    matchedContainer.innerHTML = ''; missingContainer.innerHTML = '';

    data.skills_data.matched.forEach(skill => {
        matchedContainer.innerHTML += `<span class="tag tag-success"><i class="ph-bold ph-check"></i> ${skill}</span>`;
    });
    data.skills_data.missing.forEach(skill => {
        missingContainer.innerHTML += `<span class="tag tag-danger"><i class="ph-bold ph-x"></i> ${skill}</span>`;
    });

    // Roadmap
    const roadmapContainer = document.getElementById('roadmap-container');
    roadmapContainer.innerHTML = '';
    data.actionable_insights.roadmap.forEach((step, index) => {
        roadmapContainer.innerHTML += `
            <div class="timeline-step">
                <div class="step-number">${index + 1}</div>
                <div class="step-text">${step}</div>
            </div>`;
    });

    // Projects
    const projectsContainer = document.getElementById('projects-container');
    projectsContainer.innerHTML = '';
    data.actionable_insights.recommended_projects.forEach((project, index) => {
        projectsContainer.innerHTML += `
            <div class="project-card">
                <h3><i class="ph-fill ph-rocket"></i> Project ${index + 1}</h3>
                <p>${project}</p>
            </div>`;
    });

    // Resume Tips
    const tipsContainer = document.getElementById('resume-tips');
    tipsContainer.innerHTML = '';
    data.actionable_insights.resume_optimization_tips.forEach(tip => {
        tipsContainer.innerHTML += `<li>${tip}</li>`;
    });

    // Render the beautiful charts
    renderCharts(data);
}

function renderCharts(data) {
    if(progressChartInstance) progressChartInstance.destroy();
    if(radarChartInstance) radarChartInstance.destroy();
    if(barChartInstance) barChartInstance.destroy();

    // 1. Doughnut Chart (In Progress Tracker Card)
    const ctxProgress = document.getElementById('progressChart').getContext('2d');
    progressChartInstance = new Chart(ctxProgress, {
        type: 'doughnut',
        data: {
            labels: ['Verified Skills', 'Missing Skills'],
            datasets: [{
                data: [data.progress_tracker.current_skills_count, data.skills_data.missing.length],
                backgroundColor: ['#10b981', 'rgba(255, 255, 255, 0.1)'],
                borderColor: ['rgba(0,0,0,0)', 'rgba(255,255,255,0.2)'],
                borderWidth: 1,
                hoverOffset: 4
            }]
        },
        options: { responsive: true, maintainAspectRatio: false, cutout: '75%', plugins: { legend: { position: 'right' } } }
    });

    // 2. Radar Chart (In Analytics Card)
    const ctxRadar = document.getElementById('radarChart').getContext('2d');
    radarChartInstance = new Chart(ctxRadar, {
        type: 'radar',
        data: {
            labels: ['Tech Skills', 'Education', 'Bonus', 'Alignment', 'Confidence'],
            datasets: [{
                label: 'Profile Strength',
                data: [
                    (data.analytics.score_breakdown.skills_score / 70) * 100, 
                    (data.analytics.score_breakdown.education_score / 30) * 100, 
                    data.analytics.score_breakdown.achievement_bonus * 5, 
                    85, // Estimated alignment
                    data.analytics.confidence_score * 100
                ],
                backgroundColor: 'rgba(99, 102, 241, 0.4)', borderColor: '#6366f1',
                pointBackgroundColor: '#818cf8', pointBorderColor: '#fff'
            }]
        },
        options: { 
            responsive: true, maintainAspectRatio: false, 
            scales: { r: { beginAtZero: true, max: 100, ticks: { display: false }, grid: { color: 'rgba(255,255,255,0.1)' }, angleLines: { color: 'rgba(255,255,255,0.1)' } } },
            plugins: { legend: { display: false } }
        }
    });

    // 3. Bar Chart (In Profile Expander)
    const ctxBar = document.getElementById('barChart').getContext('2d');
    barChartInstance = new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: ['Skill Volume Analysis'],
            datasets: [
                { label: 'Matched', data: [data.progress_tracker.current_skills_count], backgroundColor: '#10b981', borderRadius: 6 },
                { label: 'Missing', data: [data.skills_data.missing.length], backgroundColor: '#ef4444', borderRadius: 6 }
            ]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });
}