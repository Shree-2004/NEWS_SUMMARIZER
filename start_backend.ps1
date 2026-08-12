# ============================================
# Start NEWS_SUMMARIZER Backend with Real-Time Scheduler
# ============================================

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Starting NEWS_SUMMARIZER Backend" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Activate conda environment
Write-Host "Activating news_env environment..." -ForegroundColor Yellow
conda activate news_env

# Navigate to project directory
Set-Location "c:\Users\Shree Londhe\Desktop\NEWS_SUMMARIZER"

# Start backend with scheduler
Write-Host "`nStarting backend server with real-time scheduler..." -ForegroundColor Yellow
Write-Host "Backend will be available at: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "API Docs: http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host "Scheduler Status: http://127.0.0.1:8000/scheduler/status`n" -ForegroundColor Green

Write-Host "Look for this message:" -ForegroundColor Yellow
Write-Host "  ✅ Real-time scheduler started: Fetching news every 6 hours`n" -ForegroundColor Green

# Start uvicorn
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
