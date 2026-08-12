# 🚀 How to Run NEWS_SUMMARIZER

## ✅ Quick Start Guide

### Prerequisites
- ✅ Conda environment `news_env` activated
- ✅ PostgreSQL database running (`news_bias_db`)
- ✅ All dependencies installed in `news_env`

---

## 🎯 Running the Complete Application

You need to run **TWO services** in separate terminals:

### **Terminal 1: Backend API Server**

```powershell
# Navigate to project root
cd "c:\Users\Shree Londhe\Desktop\NEWS_SUMMARIZER"

# Activate conda environment
conda activate news_env

# Start the FastAPI backend (IMPORTANT: Run from project root, not backend folder!)
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Application startup complete.
```

---

### **Terminal 2: Frontend UI (Streamlit)**

```powershell
# Navigate to project root
cd "c:\Users\Shree Londhe\Desktop\NEWS_SUMMARIZER"

# Activate conda environment
conda activate news_env

# Start the Streamlit frontend
streamlit run frontend/app.py
```

**Expected Output:**
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

---

## 🌐 Access the Application

Once both services are running:

- **📱 Frontend Dashboard**: http://localhost:8501
- **📚 API Documentation**: http://localhost:8000/docs
- **🔍 API Health Check**: http://localhost:8000/health

---

## 🔄 Running the Data Pipeline (Fetch & Process Articles)

### Option 1: Via Frontend UI
1. Open http://localhost:8501
2. Click **"🔄 Fetch New Articles"** in the sidebar
3. Wait for processing to complete
4. Refresh the page to see new articles

### Option 2: Via Command Line

```powershell
# Navigate to project root
cd "c:\Users\Shree Londhe\Desktop\NEWS_SUMMARIZER"

# Activate conda environment
conda activate news_env

# Run the workflow pipeline
cd backend
python workflow.py
```

This will:
1. ✅ Fetch articles from RSS feeds
2. ✅ Preprocess and clean content
3. ✅ Cluster similar articles
4. ✅ Analyze bias and sentiment
5. ✅ Generate summaries
6. ✅ Save to PostgreSQL database

---

## ⚠️ Common Issues & Solutions

### Issue 1: "No module named 'backend'" Error
**Cause**: Running uvicorn from wrong directory

**Solution**: Always run uvicorn from the **project root**, not the backend folder:
```powershell
# ❌ WRONG (from backend folder)
cd backend
uvicorn main:app --reload

# ✅ CORRECT (from project root)
cd "c:\Users\Shree Londhe\Desktop\NEWS_SUMMARIZER"
uvicorn backend.main:app --reload
```

### Issue 2: Database Connection Failed
**Solution**: Check PostgreSQL is running and credentials in `.env` are correct
```powershell
# Test database connection
python test_db_connection.py
```

### Issue 3: API Error 500 on Frontend
**Solution**: Check backend terminal for errors. Ensure backend is running and healthy:
```powershell
curl http://127.0.0.1:8000/health
```

### Issue 4: No Articles Showing
**Solution**: You need to fetch articles first:
```powershell
cd backend
python workflow.py
```

---

## 🛑 Stopping the Application

Press `Ctrl+C` in each terminal to stop the services.

---

## 📊 Testing the System

### Test Database Connection
```powershell
conda activate news_env
python test_db_connection.py
```

### View Articles Directly
```powershell
conda activate news_env
python view_articles_direct.py
```

### Run API Tests
```powershell
conda activate news_env
pytest tests/ -v
```

---

## 🎯 Workflow Summary

```
1. Start Backend (Terminal 1)
   ↓
2. Start Frontend (Terminal 2)
   ↓
3. Open http://localhost:8501
   ↓
4. Click "Fetch New Articles" OR run workflow.py
   ↓
5. Browse articles, clusters, and bias analysis
```

---

## 📝 Environment Details

- **Conda Environment**: `news_env`
- **Python Version**: 3.11
- **Database**: PostgreSQL (`news_bias_db`)
- **Backend Port**: 8000
- **Frontend Port**: 8501

---

**✨ You're all set! Enjoy analyzing news bias!**
