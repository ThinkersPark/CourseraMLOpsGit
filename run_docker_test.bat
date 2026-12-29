@echo off
REM Simple test script: start container detached, wait, check /health, show logs, stop
cd /d %~dp0
echo Removing any existing test container...
docker rm -f mlops-api-test 2>nul || echo no existing container

echo Starting container (detached)...
docker run -d --rm --name mlops-api-test -p 8080:8080 mlops-api:test

echo Waiting for container to initialize (15s)...
timeout /t 15 /nobreak >nul

echo Checking /health...
curl -s http://127.0.0.1:8080/health || echo HEALTH CHECK FAILED

echo Showing recent container logs...
docker logs --tail 200 mlops-api-test

echo Stopping container...
docker stop mlops-api-test >nul 2>&1 || echo container stop failed or already removed
echo Done.
