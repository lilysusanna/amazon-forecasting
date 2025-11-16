# Git Repository Setup Guide

## ✅ Repository Initialized

Your Git repository has been successfully created with all project files!

**Commit Details:**
- Commit Hash: `c8c3d2e`
- Files: 24 files committed
- Total Lines: 13,216+ lines of code
- Branch: `master`

---

## 📤 How to Push to GitHub

### Option 1: Create New GitHub Repository (Recommended)

#### Step 1: Create Repository on GitHub
1. Go to https://github.com/new
2. Fill in details:
   - **Repository name**: `amazon-fresh-forecasting`
   - **Description**: `Time Series Analysis: Multi-model price forecasting system for Amazon Fresh India with FastAPI and interactive dashboard`
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
3. Click "Create repository"

#### Step 2: Connect Local Repo to GitHub
```powershell
# Add GitHub remote (replace YOUR-USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR-USERNAME/amazon-fresh-forecasting.git

# Verify remote
git remote -v

# Push to GitHub
git branch -M main
git push -u origin main
```

#### Step 3: Verify Upload
Visit: `https://github.com/YOUR-USERNAME/amazon-fresh-forecasting`

---

### Option 2: Using GitHub Desktop (Easier)

1. **Download GitHub Desktop**: https://desktop.github.com/
2. **Install and login** to your GitHub account
3. **Add existing repository**:
   - File → Add Local Repository
   - Choose: `C:\Users\susan\OneDrive\Desktop\Data Science\IITJ\TSA`
4. **Publish repository**:
   - Click "Publish repository" button
   - Choose name and visibility
   - Click "Publish"

---

### Option 3: Using VS Code Git Extension

1. **Open Source Control** (Ctrl+Shift+G)
2. **Click "..." menu** → "Remote" → "Add Remote"
3. **Enter GitHub URL**: `https://github.com/YOUR-USERNAME/amazon-fresh-forecasting.git`
4. **Push**: Click "..." → "Push to..." → "origin"

---

## 📊 What's Included in Repository

### Code Files (24 files)
- `amazon_fresh_pipeline.py` - Main API server (1,276 lines)
- `generate_forecasts.py` - Forecast generation script
- `expand_historical_data.py` - Historical data creation
- `scrape_historical.py` - Web scraping module
- `check_forecasts.py` - Database verification
- `export_dataset.py` - Dataset export utility
- `requirements.txt` - Python dependencies
- `.gitignore` - Files to exclude from Git

### Documentation (10+ files)
- `README.md` - Complete project documentation
- `API_DOCUMENTATION.md` - 26 API endpoints reference
- `PROJECT_REPORT.tex` - Academic LaTeX report
- `PROJECT_SUMMARY.md` - Project overview
- `SUBMISSION_INSTRUCTIONS.md` - Academic submission guide
- `FORECAST_GENERATION_SUMMARY.md` - Forecast details
- `forecasting_type_analysis.md` - Methodology analysis

### Excluded Files (via .gitignore)
✅ Database files (`amazon_fresh.db`) - Too large for Git
✅ Virtual environment (`tsaenv/`) - User should create their own
✅ Python cache files (`__pycache__/`)
✅ Exported datasets (`exported_dataset/`) - Generated on demand
✅ IDE settings (`.vscode/`, `.idea/`)

---

## 🔐 Authentication Options

### Using HTTPS (Simpler)
```powershell
# You'll be prompted for username and password
git push -u origin main
```

**Note**: GitHub now requires Personal Access Tokens instead of passwords.

#### Create Personal Access Token:
1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token (classic)
3. Select scopes: `repo` (all repository permissions)
4. Copy token (you won't see it again!)
5. Use token as password when pushing

### Using SSH (More Secure)
```powershell
# Generate SSH key
ssh-keygen -t ed25519 -C "susan@iitj.ac.in"

# Copy public key
cat ~/.ssh/id_ed25519.pub

# Add to GitHub: Settings → SSH and GPG keys → New SSH key
# Paste the public key

# Use SSH URL instead
git remote set-url origin git@github.com:YOUR-USERNAME/amazon-fresh-forecasting.git

# Push
git push -u origin main
```

---

## 📝 Making Updates

### After Making Changes
```powershell
# Check status
git status

# Stage changes
git add .

# Commit with message
git commit -m "Updated forecasting models and fixed API endpoints"

# Push to GitHub
git push
```

### View Commit History
```powershell
git log --oneline
```

### Create Feature Branch
```powershell
# Create and switch to new branch
git checkout -b feature/add-lstm-model

# Make changes, commit, push
git push -u origin feature/add-lstm-model

# Merge back to main (via GitHub Pull Request)
```

---

## 🌐 GitHub Repository Features to Enable

### 1. Repository Description
Add description and tags:
- **Description**: "Time Series forecasting for Amazon Fresh India prices using Prophet, XGBoost, and Random Forest with FastAPI"
- **Topics**: `time-series`, `forecasting`, `fastapi`, `machine-learning`, `prophet`, `xgboost`, `price-prediction`, `web-scraping`, `api`, `python`

### 2. README Preview
GitHub will automatically display `README.md` on repository homepage

### 3. GitHub Pages (Optional)
Host documentation:
- Settings → Pages → Source: Deploy from branch `main` → `/docs`

### 4. Releases
Create release for academic submission:
```powershell
git tag -a v1.0 -m "Academic submission version - November 2025"
git push origin v1.0
```

Then on GitHub: Releases → Create new release → v1.0

### 5. Enable Issues
For tracking bugs and features:
- Settings → Features → Issues ✅

---

## 📦 Repository URL Format

After creating on GitHub, your repository will be at:

**HTTPS**: `https://github.com/YOUR-USERNAME/amazon-fresh-forecasting.git`
**SSH**: `git@github.com:YOUR-USERNAME/amazon-fresh-forecasting.git`
**Web**: `https://github.com/YOUR-USERNAME/amazon-fresh-forecasting`

---

## 🎓 For Academic Submission

### Include in LaTeX Report
Update `PROJECT_REPORT.tex` Appendix with your actual GitHub URL:

```latex
\subsection{GitHub Repository}
\textbf{Code Repository}: \url{https://github.com/YOUR-USERNAME/amazon-fresh-forecasting}
```

### Share Links
- **Repository**: `https://github.com/YOUR-USERNAME/amazon-fresh-forecasting`
- **README**: `https://github.com/YOUR-USERNAME/amazon-fresh-forecasting#readme`
- **Code**: `https://github.com/YOUR-USERNAME/amazon-fresh-forecasting/tree/main`

---

## ✅ Verification Checklist

After pushing to GitHub, verify:

- [ ] All 24 files are visible on GitHub
- [ ] README.md displays correctly on repository homepage
- [ ] Code syntax highlighting works
- [ ] File sizes are appropriate (no large database files)
- [ ] Repository is set to correct visibility (Public/Private)
- [ ] Topics/tags are added
- [ ] Description is set
- [ ] GitHub URL is added to LaTeX report

---

## 🔄 Clone Repository (For Others)

Anyone can clone your repository (if public):

```powershell
# Clone repository
git clone https://github.com/YOUR-USERNAME/amazon-fresh-forecasting.git

# Navigate to directory
cd amazon-fresh-forecasting

# Setup environment
python -m venv tsaenv
.\tsaenv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run pipeline
python generate_forecasts.py
python amazon_fresh_pipeline.py --api
```

---

## 📞 Need Help?

**Git Documentation**: https://git-scm.com/doc
**GitHub Guides**: https://guides.github.com/
**VS Code Git**: https://code.visualstudio.com/docs/sourcecontrol/overview

---

## 🎉 Repository Statistics

Your repository includes:
- **13,216+** lines of code
- **24** files committed
- **3** forecasting models
- **26** API endpoints
- **5,320** price records (in database)
- **3,213** forecasts generated
- **24** products tracked

**Ready for academic submission and portfolio showcase!**
