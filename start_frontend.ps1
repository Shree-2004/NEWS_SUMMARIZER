# ============================================
# Start NEWS_SUMMARIZER Frontend (Streamlit)
# ============================================

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Starting NEWS_SUMMARIZER Frontend" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Activate conda environment
Write-Host "Activating news_env environment..." -ForegroundColor Yellow
conda activate news_env

# Navigate to project directory
Set-Location "c:\Users\Shree Londhe\Desktop\NEWS_SUMMARIZER"

# Start frontend
Write-Host "`nStarting Streamlit frontend..." -ForegroundColor Yellow
Write-Host "Frontend will be available at: http://localhost:8501`n" -ForegroundColor Green

# Start streamlit
streamlit run frontend/app.py
