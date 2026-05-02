# AQI Dashboard Fixes & City Scores
Status: 🚀 In Progress

## Step 1: Fix Stats Display [✅ DONE]
- [x] Edit app.js: Rename pollutant_levels → pollutants in simulated data
- [x] Add confidence: 0.92 to simulated prediction
- [x] Fallback in updateCharts for key compatibility

## Step 2: Test Core Metrics [✅ DONE]
- [x] Run `start project\\frontend\\index.html`
- [x] Verify AQI, confidence, radar chart populate

## Step 3: Add City Scores Leaderboard [✅ DONE]
- [x] Add rankings table in index.html bottom (id="cityRankingsTable")
- [x] JS function for simulated city scores (CITY_RANKINGS + updateCityRankings())
- [x] Style with space theme (.ranking-row etc.)

## Step 4: Backend Compatibility [Optional]
- [ ] Fix API payload or disable fallback

## Step 5: Complete
- [ ] attempt_completion
