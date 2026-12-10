@echo off
setlocal enabledelayedexpansion
title Hugs and Giggles - Sync & Upload to GitHub

cd /d "%~dp0"

echo ============================================================
echo   Hugs and Giggles - Sync ^& Upload to GitHub
echo ============================================================
echo.

where git >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git is not installed on this computer.
    echo Please install Git from: https://git-scm.com/downloads
    echo.
    pause
    exit /b 1
)

if not exist ".git" (
    echo Initializing Git repository...
    git init -b main
)

git checkout -B main >nul 2>&1

git remote get-url origin >nul 2>&1
if errorlevel 1 (
    git remote add origin https://github.com/PopeyeTheSailorMan-IND/HugsAndGigglesPreSchool.git
) else (
    git remote set-url origin https://github.com/PopeyeTheSailorMan-IND/HugsAndGigglesPreSchool.git
)

git config user.name >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git user name is not set on this computer.
    echo Run these two commands once in Command Prompt:
    echo   git config --global user.name "Your Name"
    echo   git config --global user.email "your-email@example.com"
    echo.
    pause
    exit /b 1
)

echo [1/4] Scanning all files in the project folder...
git add -A

git diff --cached --quiet
if errorlevel 1 (
    set "COMMIT_MSG=Sync update - %date% %time:~0,5%"
    echo [2/4] Saving your changes locally ^("!COMMIT_MSG!"^)...
    git commit -m "!COMMIT_MSG!"
    if errorlevel 1 (
        echo.
        echo [ERROR] Could not save ^(commit^) your changes.
        pause
        exit /b 1
    )
) else (
    echo [2/4] No new local changes to save.
)

echo.
echo [3/4] Connecting to GitHub and checking for updates...
git ls-remote --heads origin main > "%TEMP%\hg_remote_check.txt"
if errorlevel 1 (
    del "%TEMP%\hg_remote_check.txt" >nul 2>&1
    echo.
    echo [ERROR] Could not connect to GitHub.
    echo - Check your internet connection.
    echo - If a GitHub sign-in window appeared, complete sign-in and run this file again.
    echo.
    pause
    exit /b 1
)

set "REMOTE_HAS_MAIN="
for /f "usebackq delims=" %%i in ("%TEMP%\hg_remote_check.txt") do set "REMOTE_HAS_MAIN=%%i"
del "%TEMP%\hg_remote_check.txt" >nul 2>&1

if defined REMOTE_HAS_MAIN (
    echo Downloading any updates from GitHub...
    git pull --rebase origin main
    if errorlevel 1 (
        echo.
        echo [WARNING] Automatic sync stopped because the same file was edited on both computers.
        echo Please resolve the conflict before uploading again.
        echo.
        pause
        exit /b 1
    )
) else (
    echo First-time upload detected ^(GitHub repository is empty^).
)

echo.
echo [4/4] Uploading everything to GitHub...
git push -u origin main
if errorlevel 1 (
    echo.
    echo [ERROR] Upload failed.
    echo - Make sure you are signed into GitHub with access to this repository.
    echo - Try running this file one more time.
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   SUCCESS! Everything is synced and uploaded to GitHub.
echo   https://github.com/PopeyeTheSailorMan-IND/HugsAndGigglesPreSchool
echo ============================================================
echo.
pause
