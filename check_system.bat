@echo off
echo ============================================================
echo System Prerequisites Check
echo ============================================================
echo.

echo Checking Python...
python --version 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10+ from python.org
) else (
    echo [OK] Python is installed
)
echo.

echo Checking Java...
java -version 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Java is not installed or not in PATH
    echo Please install Java 17+ from adoptium.net
) else (
    echo [OK] Java is installed
)
echo.

echo Checking Maven...
mvn -version 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Maven is not installed or not in PATH
    echo Please install Maven 3.8+ from maven.apache.org
) else (
    echo [OK] Maven is installed
)
echo.

echo ============================================================
echo Running Python Service Validation...
echo ============================================================
cd backend\python-agent-service
if exist test_setup.py (
    python test_setup.py
) else (
    echo [ERROR] test_setup.py not found
)

pause

@REM Made with Bob
