@echo off
setlocal enabledelayedexpansion
title Hugs and Giggles - New PC Setup

cd /d "%~dp0"
set "PROJECT_DIR=%~dp0"
if "%PROJECT_DIR:~-1%"=="\" set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"

echo ============================================================
echo   Hugs and Giggles - New PC Setup Wizard
echo ============================================================
echo.
echo Note: Poster Maker, Dashboard, Forms, and Teacher Uploader
echo       all run directly in Chrome/Edge (no Python/Node needed).
echo       This setup only installs Git for 1-click GitHub sync.
echo.

:: ------------------------------------------------------------
:: 1. Check & Install Git for Windows if missing
:: ------------------------------------------------------------
echo [1/4] Checking Git installation...
where git >nul 2>&1
if errorlevel 1 (
    if exist "C:\Program Files\Git\cmd\git.exe" (
        set "PATH=%PATH%;C:\Program Files\Git\cmd"
    ) else if exist "C:\Program Files (x86)\Git\cmd\git.exe" (
        set "PATH=%PATH%;C:\Program Files (x86)\Git\cmd"
    )
)

where git >nul 2>&1
if errorlevel 1 (
    echo Git is NOT installed. Installing Git for Windows automatically...
    where winget >nul 2>&1
    if errorlevel 1 (
        echo.
        echo [ACTION NEEDED] Automatic installer ^(winget^) was not found.
        echo Opening Git download page in your browser...
        start "" "https://git-scm.com/download/win"
        echo Please install Git ^(keep default options^), then run Setup_New_PC.bat again.
        echo.
        pause
        exit /b 1
    )

    winget install --id Git.Git -e --source winget --accept-package-agreements --accept-source-agreements
    if errorlevel 1 (
        echo.
        echo [ACTION NEEDED] Could not auto-install Git via winget.
        echo Opening Git download page in your browser...
        start "" "https://git-scm.com/download/win"
        echo Please install Git manually, then run Setup_New_PC.bat again.
        echo.
        pause
        exit /b 1
    )

    if exist "C:\Program Files\Git\cmd\git.exe" (
        set "PATH=%PATH%;C:\Program Files\Git\cmd"
    ) else if exist "C:\Program Files (x86)\Git\cmd\git.exe" (
        set "PATH=%PATH%;C:\Program Files (x86)\Git\cmd"
    )
)

where git >nul 2>&1
if errorlevel 1 (
    echo.
    echo Git was installed. Please CLOSE this window and double-click
    echo Setup_New_PC.bat one more time to finish the remaining steps.
    echo.
    pause
    exit /b 0
)
echo       OK - Git is ready.

:: ------------------------------------------------------------
:: 2. Configure Git Name & Email if missing
:: ------------------------------------------------------------
echo.
echo [2/4] Checking your Git identity...
git config --global user.name >nul 2>&1
if errorlevel 1 (
    echo.
    set /p "GIT_NAME=Enter your Full Name (for GitHub history): "
    if not "!GIT_NAME!"=="" git config --global user.name "!GIT_NAME!"
)

git config --global user.email >nul 2>&1
if errorlevel 1 (
    set /p "GIT_EMAIL=Enter your GitHub Email address: "
    if not "!GIT_EMAIL!"=="" git config --global user.email "!GIT_EMAIL!"
)
echo       OK - Git user configured.

:: ------------------------------------------------------------
:: 3. Verify GitHub Repository Connection
:: ------------------------------------------------------------
echo.
echo [3/4] Checking GitHub repository connection...
if not exist ".git" (
    echo       Note: This folder was downloaded as a ZIP ^(no .git folder^).
    echo       Connecting it to GitHub history now...
    git init -b main >nul 2>&1
    git remote add origin https://github.com/PopeyeTheSailorMan-IND/HugsAndGigglesPreSchool.git >nul 2>&1
    git fetch origin main
    if not errorlevel 1 (
        git reset --mixed origin/main >nul 2>&1
        git branch --set-upstream-to=origin/main main >nul 2>&1
    )
) else (
    git remote get-url origin >nul 2>&1
    if errorlevel 1 (
        git remote add origin https://github.com/PopeyeTheSailorMan-IND/HugsAndGigglesPreSchool.git
    )
)
echo       OK - Connected to HugsAndGigglesPreSchool on GitHub.

:: ------------------------------------------------------------
:: 4. Create "Upload to GitHub" Shortcut with Custom Icon
:: ------------------------------------------------------------
echo.
echo [4/4] Creating "Upload to GitHub" shortcut icon in this folder...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d = $env:PROJECT_DIR; $ws = New-Object -ComObject WScript.Shell; $lnk = $ws.CreateShortcut((Join-Path $d 'Upload to GitHub.lnk')); $lnk.TargetPath = (Join-Path $d 'Upload_to_GitHub.bat'); $lnk.WorkingDirectory = $d; $ico = Join-Path $d '.agents\github_upload.ico'; if (Test-Path $ico) { $lnk.IconLocation = ($ico + ',0') }; $lnk.Description = 'Sync and Upload Hugs and Giggles Project to GitHub'; $lnk.Save()"
if errorlevel 1 (
    echo       [Note] Could not create shortcut automatically, you can still use Upload_to_GitHub.bat directly.
) else (
    echo       OK - "Upload to GitHub" icon shortcut created.
)

echo.
echo ============================================================
echo   SETUP COMPLETE. You are ready to use the project.
echo ============================================================
echo   - Open "Project_Dashboard.html" or "Poster_Maker.html" in Chrome/Edge.
echo   - Double-click "Upload to GitHub" whenever you want to Pull and Push.
echo.
pause
