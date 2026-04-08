@echo off
REM VidForge - Push to GitHub

echo ========================================
echo VidForge - Initial GitHub Push
echo ========================================
echo.

REM Check if git is installed
where git >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Git is not installed.
    echo Please install Git from: https://git-scm.com/
    echo.
    echo After installing, run this script again.
    pause
    exit /b
)

echo Step 1: Creating local Git repository...
cd /d "%~dp0..\LocalVidSearch"
git init
git add .
git commit -m "v1.0.0 - LocalVidSearch: Semantic video search with local Ollama models"

echo.
echo Step 2: Creating GitHub repository...
echo.
echo Please create a new repository at: https://github.com/new
echo Repository name: LocalVidSearch
echo Description: Semantic video search using local Ollama models
echo.
set /p REPO_URL="Paste your GitHub repository URL here: "

echo.
echo Step 3: Pushing to GitHub...
git remote add origin %REPO_URL%
git branch -M main
git push -u origin main

echo.
echo ========================================
echo SUCCESS! Your project is on GitHub!
echo ========================================
echo.
echo Next steps:
echo 1. Add topics/tags: python, video, ollama, ai, search
echo 2. Add README
echo 3. Share on Product Hunt!
echo.
pause