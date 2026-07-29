<#
.SYNOPSIS
Setup script for the Customer Feedback Intelligence System.

.DESCRIPTION
Running this script first automatically creates all the necessary folders, 
blank files, and sets up your environment based on the specification. 
This prevents "token wastage" because you won't have to ask the AI to generate 
repetitive commands to create files one by one.
#>

Write-Host "🚀 Starting Project Setup..." -ForegroundColor Cyan

# 1. Create standard folders based on the spec
Write-Host "📁 Creating project folders..."
New-Item -ItemType Directory -Force -Path "agents" | Out-Null
New-Item -ItemType Directory -Force -Path "api" | Out-Null
New-Item -ItemType Directory -Force -Path "data" | Out-Null
New-Item -ItemType Directory -Force -Path "tests" | Out-Null

# 2. Create blank Python files for the AI to fill in later
Write-Host "📄 Creating blank Python files..."
New-Item -ItemType File -Force -Path "agents\__init__.py" | Out-Null
New-Item -ItemType File -Force -Path "agents\sentiment_agent.py" | Out-Null
New-Item -ItemType File -Force -Path "agents\topic_agent.py" | Out-Null
New-Item -ItemType File -Force -Path "agents\urgency_agent.py" | Out-Null
New-Item -ItemType File -Force -Path "agents\insight_agent.py" | Out-Null
New-Item -ItemType File -Force -Path "api\__init__.py" | Out-Null
New-Item -ItemType File -Force -Path "api\endpoints.py" | Out-Null
New-Item -ItemType File -Force -Path "main.py" | Out-Null

# 3. Create requirements.txt for dependencies
Write-Host "📦 Creating requirements.txt..."
$requirements = @"
fastapi
uvicorn
python-dotenv
openai
"@
Set-Content -Path "requirements.txt" -Value $requirements

# 4. Setup Virtual Environment (Python)
Write-Host "🐍 Creating Python Virtual Environment (this might take a few seconds)..."
python -m venv venv

Write-Host ""
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host "Your project structure is ready! By having these files already created, you save a lot of AI tokens during development."
Write-Host ""
Write-Host "👉 NEXT STEPS - Run these two commands in your terminal:" -ForegroundColor Yellow
Write-Host "1. .\venv\Scripts\activate"
Write-Host "2. pip install -r requirements.txt"
