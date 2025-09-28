@echo off
setlocal enabledelayedexpansion

title Whisper-large-v3

:: Pythonインストールチェック
python --version >nul 2>&1
if errorlevel 1 (
    echo エラー: Pythonがインストールされていません。
    pause
    exit /b 1
)

:: faster-whisperライブラリチェック
python -c "import faster_whisper" >nul 2>&1
if errorlevel 1 (
    echo faster-whisperライブラリをインストール中...
    pip install faster-whisper
    if errorlevel 1 (
        echo ライブラリのインストールに失敗しました。
        pause
        exit /b 1
    )
)

:: Pythonスクリプトの存在確認
set SCRIPT_PATH=%~dp0whisper_transcription.py
if not exist "%SCRIPT_PATH%" (
    echo エラー: whisper_transcription.py が見つかりません。
    echo パス: %SCRIPT_PATH%
    echo.
    echo whisper_transcription.py を同じフォルダに配置してください。
    echo.
    pause
    exit /b 1
)

:: 処理開始メッセージ
echo 処理を開始します...
echo.
echo 処理ファイル数: %*
for %%i in (%*) do (
    echo    - %%~nxi
)
echo.

:: Pythonスクリプト実行
echo whisper文字起こし処理中...
echo ================================================
echo.

python "%SCRIPT_PATH%" %*

:: 結果チェック
if errorlevel 1 (
    echo.
    echo ================================================
    echo 処理中にエラーが発生しました。
    echo.
    echo トラブルシューティング:
    echo    1. ファイルが破損していないか確認
    echo    2. ディスク容量が十分か確認
    echo    3. ファイル形式が対応しているか確認
    echo    4. GPU使用時はCUDA環境を確認
    echo.
    echo 問題が解決しない場合は、エラーメッセージを保存してください。
    echo ================================================
) else (
    echo.
    echo ================================================
    echo 文字起こし処理が完了しました！
    echo.
    echo 結果ファイルは変換元ファイルと同じ場所に保存されました:
    for %%i in (%*) do (
        set "filename=%%~ni"
        set "filepath=%%~dpi"
        echo    - !filepath!!filename!_文字起こし.txt
    )
    echo.
    echo ================================================
)

echo.
echo 処理完了 - 何かキーを押して終了...
pause > nul