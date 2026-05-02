
/**
 * ============================================================================
 * AIR QUALITY INDEX DASHBOARD - FRONTEND JAVASCRIPT
 * ============================================================================
 * Handles API communication, chart rendering, and UI interactions
 * ============================================================================
 */

// ============================================================================
// CONFIGURATION
// ============================================================================

const API_BASE_URL = 'http://localhost:8000';
const FALLBACK_MODE = true; // Set to true to use simulated data if API fails

// AQI Category mappings
const AQI_CATEGORIES = {
    'Good': { min: 0, max: 50, color: '#00e400', advice: 'Air quality is satisfactory. Enjoy outdoor activities!' },
    'Satisfactory': { min: 51, max: 100, color: '#92d050', advice: 'Air quality is acceptable. No significant risks.' },
    'Moderate': { min: 101, max: 200, color: '#ffff00', advice: 'Sensitive individuals should limit prolonged outdoor exertion.' },
    'Poor': { min: 201, max: 300, color: '#ff7e00', advice: 'Everyone may experience effects. Limit outdoor activities.' },
    'Very Poor': { min: 301, max: 400, color: '#ff0000', advice: 'Health warnings. Avoid outdoor exercise. Use air purifier.' },
    'Severe': { min: 401, max: 9999, color: '#8f3f97', advice: 'Emergency conditions. Stay indoors. Wear mask outside.' }
};

// Zone names
const ZONE_NAMES = [
    'Industrial Zone',
    'Residential Zone', 
    'Commercial Zone',
    'Mixed Zone',
    'Clean Zone'
];

// City rankings data (top 10 Indian cities)
const CITY_RANKINGS = [
    {city: 'Mumbai', aqi: 85, category: 'Satisfactory'},
    {city: 'Pune', aqi: 92, category: 'Satisfactory'},
    {city: 'Chennai', aqi: 110, category: 'Moderate'},
    {city: 'Hyderabad', aqi: 125, category: 'Moderate'},
    {city: 'Bangalore', aqi: 140, category: 'Moderate'},
    {city: 'Ahmedabad', aqi: 165, category: 'Poor'},
    {city: 'Kolkata', aqi: 210, category: 'Poor'},
    {city: 'Delhi', aqi: 285, category: 'Very Poor'},
    {city: 'Lucknow', aqi: 320, category: 'Very Poor'},
    {city: 'Kanpur', aqi: 355, category: 'Severe'}
].sort((a, b) => a.aqi - b.aqi);

// ============================================================================
// STATE
// ============================================================================

let radarChart = null;
let trendChart = null;
let isApiConnected = false;

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('Initializing Air Quality Dashboard...');
    
    // Setup event listeners
    setupEventListeners();
    
    // Check API connection
    checkApiConnection();
    
    // Initialize charts
    initializeCharts();
    
    // Initialize city rankings table
    updateCityRankings();
});

// ============================================================================
// EVENT LISTENERS
// ============================================================================

function setupEventListeners() {
    const form = document.getElementById('predictForm');
    if (form) {
        form.addEventListener('submit', handlePrediction);
    }
    
    // Hour slider
    const hourSlider = document.getElementById('hour');
    const hourValue = document.getElementById('hourValue');
    if (hourSlider && hourValue) {
        hourSlider.addEventListener('input', (e) => {
            const hour = parseInt(e.target.value);
            hourValue.textContent = `${hour.toString().padStart(2, '0')}:00`;
        });
    }
}

// ============================================================================
// API CONNECTION
// ============================================================================

async function checkApiConnection() {
    const statusDot = document.getElementById('apiStatus');
    const statusText = document.getElementById('apiStatusText');
    
    if (FALLBACK_MODE) {
        statusDot.classList.add('status-signal');
        statusText.textContent = 'Orbital Simulation Active';
        isApiConnected = false;
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            statusDot.classList.add('status-signal');
            statusText.textContent = 'Satellite Link Active';
            isApiConnected = true;
        }
    } catch (error) {
        console.warn('Ground station offline');
        statusText.textContent = 'Fallback Mode';
        isApiConnected = false;
    }
}

// ============================================================================
// PREDICTION HANDLER
// ============================================================================

async function handlePrediction(event) {
    event.preventDefault();
    
    // Show loading
    showLoading(true);
    
    try {
        // Get form data
        const formData = getFormData();
        console.log('Predicting for city:', formData.city);
        
        let prediction;
        
        if (isApiConnected) {
            // Call API
            prediction = await callPredictApi(formData);
        } else {
            // Use fallback simulation
            prediction = getSimulatedPrediction(formData);
        }
        
        // Update UI
        displayResults(prediction);
        
    } catch (error) {
        console.error('Prediction error:', error);
        alert('Error making prediction. Using simulated data.');
        displayResults(getSimulatedPrediction(getFormData()));
    } finally {
        showLoading(false);
    }
}

// ============================================================================
// FORM DATA
// ============================================================================

function getFormData() {
    return {
        city: document.getElementById('city').value || 'Ahmedabad',
        hour: parseInt(document.getElementById('hour').value) || 12
    };
}

// ============================================================================
// API CALL
// ============================================================================

async function callPredictApi(formData) {
    const response = await fetch(`${API_BASE_URL}/predict`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
    });
    
    if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
    }
    
    return await response.json();
}

// ============================================================================
// SIMULATED PREDICTION (FALLBACK)
// ============================================================================

function getSimulatedPrediction(formData) {
    // Generate realistic simulated AQI based on city name
    const cityHash = formData.city.toLowerCase().split('').reduce((a, b) => a + b.charCodeAt(0), 0);
    const baseAQI = 100 + (cityHash % 300);
    
    // Add time-based variation
    const hourVariation = Math.sin(formData.hour * Math.PI / 12) * 30;
    const monthVariation = Math.cos(formData.month * Math.PI / 6) * 20;
    
const aqi = Math.max(10, Math.min(500, Math.round(baseAQI + hourVariation + monthVariation)));
    
    // Determine category
    let category = 'Moderate';
    for (const [cat, range] of Object.entries(AQI_CATEGORIES)) {
        if (aqi >= range.min && aqi <= range.max) {
            category = cat;
            break;
        }
    }
    
    // Get zone based on city
    const zoneIndex = cityHash % 5;
    
    // Generate pollutant levels
    const pollutantLevels = {
        'PM2.5': (aqi * 0.35 + Math.random() * 20).toFixed(1),
        'PM10': (aqi * 0.5 + Math.random() * 30).toFixed(1),
        'NO2': (aqi * 0.25 + Math.random() * 15).toFixed(1),
        'CO': (aqi * 0.008 + Math.random() * 0.5).toFixed(2),
        'SO2': (aqi * 0.05 + Math.random() * 5).toFixed(1),
        'O3': (aqi * 0.4 + Math.random() * 20).toFixed(1)
    };
    
    return {
        success: true,
        city: formData.city,
        aqi: aqi,
        category: category,
        zone: ZONE_NAMES[zoneIndex],
        pollutants: pollutantLevels,
        confidence: 0.92,
        advice: AQI_CATEGORIES[category]?.advice || 'Unknown air quality.'
    };
}

// ============================================================================
// DISPLAY RESULTS
// ============================================================================

function displayResults(prediction) {
    console.log('Displaying results:', prediction);
    
    // Update AQI value
    const aqiValue = document.getElementById('aqiValue');
    if (aqiValue) {
        aqiValue.textContent = prediction.aqi || '--';
    }
    
    // Update category
    const categoryEl = document.getElementById('aqiCategory');
    if (categoryEl) {
        categoryEl.textContent = prediction.category || '--';
        
        // Set category color
        const categoryData = AQI_CATEGORIES[prediction.category];
        if (categoryData) {
            categoryEl.style.backgroundColor = categoryData.color;
            categoryEl.style.color = prediction.category === 'Moderate' ? '#333' : '#fff';
        }
    }
    
    // Update health advice
    const healthAdvice = document.getElementById('healthAdvice');
    if (healthAdvice) {
        healthAdvice.textContent = prediction.advice || 'No advice available.';
        
        const categoryData = AQI_CATEGORIES[prediction.category];
        if (categoryData) {
            healthAdvice.style.borderLeftColor = categoryData.color;
        }
    }
    
    // Update zone
    const zoneValue = document.getElementById('zoneValue');
    if (zoneValue) {
        zoneValue.textContent = prediction.zone || '--';
    }
    
        // Update all charts & metrics
        updateCharts(prediction);
}

// ============================================================================
// CHART
// ============================================================================

function initParticles() {
    if (typeof particlesJS !== 'undefined') {
        particlesJS('particles-js', {
            particles: {
                number: { value: 80 },
                color: { value: '#ffffff' },
                shape: { type: 'circle' },
                opacity: { value: 0.5, random: true },
                size: { value: 2, random: true },
                line_linked: { enable: true, color: '#3b82f6', opacity: 0.2 },
                move: { speed: 1, random: true }
            },
            interactivity: {
                events: { onhover: { enable: true, mode: 'repulse' } }
            }
        });
    }
}

function initializeCharts() {
    // Radar Chart
    const radarCtx = document.getElementById('pollutantRadar');
    if (radarCtx) {
        radarChart = new Chart(radarCtx, {
            type: 'radar',
            data: {
                labels: ['PM2.5', 'PM10', 'NO2', 'CO', 'SO2', 'O3'],
                datasets: [{
                    label: 'Pollutants',
                    data: [0, 0, 0, 0, 0, 0],
                    backgroundColor: 'rgba(59, 130, 246, 0.2)',
                    borderColor: 'rgba(59, 130, 246, 1)',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                scales: { r: { beginAtZero: true, max: 200 } },
                plugins: { legend: { position: 'top' } }
            }
        });
    }
    
    // Trend Chart
    const trendCtx = document.getElementById('trendChart');
    if (trendCtx) {
        trendChart = new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'AQI Trend',
                    data: [],
                    borderColor: 'rgba(255, 107, 0, 1)',
                    backgroundColor: 'rgba(255, 107, 0, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true, max: 500 }
                }
            }
        });
    }
}

async function updateCharts(prediction) {
    // Update radar
    if (radarChart && (prediction.pollutants || prediction.pollutant_levels)) {
        const pollutantsObj = prediction.pollutants || prediction.pollutant_levels;
        const data = Object.values(pollutantsObj).map(p => parseFloat(p) || 0);
        radarChart.data.datasets[0].data = data;
        radarChart.update();
    }
    
    // Update trends
    if (trendChart) {
        try {
            const trends = await fetchTrends(prediction.city);
            trendChart.data.labels = trends.trends.map(t => `H${t.hour}`);
            trendChart.data.datasets[0].data = trends.trends.map(t => t.aqi);
            trendChart.update();
        } catch (e) {
            console.log('Trends unavailable');
        }
    }
    
    // Update confidence in displayResults too for fallback
    const confEl = document.getElementById('confidenceValue');
    if (confEl) {
        confEl.textContent = Math.round(((prediction.confidence || 0.92) * 100)) + '%';
    }
    if (confEl && prediction.confidence) {
        confEl.textContent = Math.round(prediction.confidence * 100) + '%';
    }
}

async function fetchTrends(city) {
    if (isApiConnected) {
        const res = await fetch(`${API_BASE_URL}/trends/${city}`);
        return res.json();
    } else {
        return { trends: Array.from({length: 24}, (_, i) => ({hour: i, aqi: 150 + Math.sin(i/2)*50 })) };
    }
}

// ============================================================================
    // CITY RANKINGS
    // ============================================================================

function updateCityRankings() {
    const rankingsContainer = document.getElementById('cityRankingsTable');
    if (!rankingsContainer) return;
    
    let html = '<div class="rankings-header"><span>🏆</span> City AQI Rankings <span>Latest Scan</span></div>';
    CITY_RANKINGS.forEach((city, index) => {
        const categoryColor = AQI_CATEGORIES[city.category]?.color || '#ccc';
        html += `
            <div class="ranking-row">
                <div class="rank">${index + 1}</div>
                <div class="city">${city.city}</div>
                <div class="aqi" style="color: ${categoryColor}">${city.aqi}</div>
                <div class="category" style="background: ${categoryColor}; color: #000;">${city.category}</div>
            </div>
        `;
    });
    rankingsContainer.innerHTML = html;
}

// ============================================================================
// UI HELPERS
// ============================================================================

function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.toggle('active', show);
    }
}

// ============================================================================
// ERROR HANDLING
// ============================================================================

window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
});

window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled rejection:', event.reason);
});

// ============================================================================
// EXPORT (for potential module use)
// ============================================================================

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        AQI_CATEGORIES,
        ZONE_NAMES,
        getFormData,
        getSimulatedPrediction,
        displayResults
    };
}
