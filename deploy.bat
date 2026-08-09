@echo off
echo ========================================
echo 프론트엔드 빌드 및 배포 시작
echo ========================================

cd frontend

echo.
echo [1/3] 프론트엔드 빌드 중...
call npm run build

if errorlevel 1 (
    echo 빌드 실패!
    pause
    exit /b 1
)

echo.
echo [2/3] 빌드 파일 복사 중...

REM templates 디렉토리 초기화
if exist ..\templates\index.html del ..\templates\index.html
if exist ..\templates\assets rmdir /s /q ..\templates\assets

REM static 디렉토리 초기화
if exist ..\static\assets rmdir /s /q ..\static\assets

REM 빌드 결과 복사
xcopy /Y /I dist\index.html ..\templates\
xcopy /E /Y /I dist\assets ..\templates\assets
xcopy /E /Y /I dist\assets ..\static\assets

REM static 루트의 파일들 복사 (logo, icon 등)
if exist dist\*.svg xcopy /Y dist\*.svg ..\static\
if exist dist\*.png xcopy /Y dist\*.png ..\static\
if exist dist\*.jpg xcopy /Y dist\*.jpg ..\static\
if exist dist\*.ico xcopy /Y dist\*.ico ..\static\

echo.
echo [3/3] 배포 완료!
echo ========================================
echo 서버를 재시작하세요: python app.py
echo ========================================

cd ..
pause
