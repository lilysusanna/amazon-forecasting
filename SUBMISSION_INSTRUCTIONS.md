# Academic Submission Instructions

## Complete Deliverables Checklist

### ✅ (i) LaTeX File
**File**: `PROJECT_REPORT.tex`

**How to Generate PDF:**

**Option 1: Using Overleaf (Recommended)**
1. Go to https://www.overleaf.com/
2. Create free account or login
3. Click "New Project" → "Upload Project"
4. Upload `PROJECT_REPORT.tex`
5. Click "Recompile" button
6. Download PDF using "Download PDF" button

**Option 2: Using Local LaTeX Installation**
```powershell
# Install MikTeX from https://miktex.org/download

# Compile LaTeX to PDF
pdflatex PROJECT_REPORT.tex
pdflatex PROJECT_REPORT.tex  # Run twice for TOC
```

### ✅ (ii) PDF File
**File**: `PROJECT_REPORT.pdf` (generated from LaTeX)

### ✅ (iii) Plagiarism Report

**Recommended Tools:**

1. **Turnitin** (via your institution)
2. **Quetext**: https://www.quetext.com/
3. **Grammarly**: https://www.grammarly.com/plagiarism-checker
4. **Duplichecker**: https://www.duplichecker.com/

Upload `PROJECT_REPORT.pdf` and download the report.

### ✅ (iv) Dataset
Run the export script:
```powershell
.\tsaenv\Scripts\Activate.ps1
python export_dataset.py
```

### ✅ (v) Programming Files
All files are in this Git repository!

---

## Running the Complete Pipeline

### Step 1: Clone Repository
```powershell
git clone <repository-url>
cd TSA
```

### Step 2: Setup Environment
```powershell
# Create virtual environment
python -m venv tsaenv

# Activate environment
.\tsaenv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Generate Forecasts
```powershell
python generate_forecasts.py
```

### Step 4: Start API Server
```powershell
python amazon_fresh_pipeline.py --api
```

### Step 5: Access Dashboard
Open browser: http://127.0.0.1:8001/visualize/dashboard

### Step 6: Export Dataset
```powershell
python export_dataset.py
```

---

## GitHub Repository Structure

```
amazon-fresh-forecasting/
├── .gitignore
├── README.md
├── requirements.txt
├── PROJECT_REPORT.tex
├── SUBMISSION_INSTRUCTIONS.md
├── amazon_fresh_pipeline.py      # Main API server
├── generate_forecasts.py          # Forecast generation
├── expand_historical_data.py      # Data expansion
├── scrape_historical.py           # Web scraper
├── check_forecasts.py             # Verification
├── export_dataset.py              # Dataset export
├── API_DOCUMENTATION.md
├── PROJECT_SUMMARY.md
└── (other documentation files)
```

---

## Quick Commands

```powershell
# Start API
python amazon_fresh_pipeline.py --api

# Check database
python check_forecasts.py

# Export data
python export_dataset.py

# View dashboard
start http://127.0.0.1:8001/visualize/dashboard

# View API docs
start http://127.0.0.1:8001/docs
```
