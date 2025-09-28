# ##  ダウンロード方法

### 推奨方法: Releases から最新版をダウンロード
1. [Releases ページ](https://github.com/8k39/Whisper-bat/releases) にアクセス
2. 最新の `whisper-transcription-tool.zip` をダウンロード
3. ZIPファイルを解凍して使用開始

### 開発者向け: GitHubから直接クローン
```bash
git clone https://github.com/8k39/Whisper-bat.git
```しツール - 使用説明書

##  ダウンロード方法

### 推奨方法: Releases から最新版をダウンロード
1. [Releases ページ](https://github.com/YOUR_USERNAME/whisper-transcription-tool/releases) にアクセス
2. 最新の `whisper-transcription-tool.zip` をダウンロード
3. ZIPファイルを解凍して使用開始

### 開発者向け: GitHubから直接クローン
```bash
git clone https://github.com/YOUR_USERNAME/whisper-transcription-tool.git
```

##  概要
このツールは、OpenAIのWhisperを使用して音声・動画ファイルからテキストを自動生成する高性能な文字起こしシステムです。ドラッグ&ドロップによる簡単操作で、複数ファイルの一括処理に対応しています。

##  主な機能
-  高精度な音声認識（Whisper large-v3モデル使用）
-  ドラッグ&ドロップによる簡単操作
-  複数ファイル同時処理
-  GPU/CPU自動選択
-  多様な音声・動画形式に対応
-  エラーハンドリングと進捗表示

##  対応ファイル形式

### 音声ファイル
- MP3, WAV, FLAC, AAC, OGG, WMA, M4A

### 動画ファイル  
- MP4, AVI, MKV, MOV, WMV, FLV, WebM

##  セットアップ手順

### 1. 前提条件の確認
- **Python 3.7以上** がインストールされていること
- **インターネット接続** が利用可能であること（初回のみ）

### 2. Python のインストール（未インストールの場合）
1. [Python公式サイト](https://www.python.org/downloads/)からPythonをダウンロード
2. インストール時に「Add Python to PATH」にチェックを入れる
3. インストール完了後、コマンドプロンプトで `python --version` を実行して確認

### 3. ライブラリのインストール
batファイルが自動的に必要なライブラリをインストールしますが、手動でも可能です：

```bash
pip install faster-whisper
```

### 4. ファイルの配置
以下の2つのファイルが同じフォルダに存在することを確認：
- `whisper_transcription.py` （メインスクリプト）
- `whisper_transcription.bat` （実行用batファイル）

##  使用方法

### 方法1: ドラッグ&ドロップ（推奨）
1. 文字起こししたい音声/動画ファイルを選択
2. `whisper_transcription.bat` にドラッグ&ドロップ
3. 処理完了を待つ
4. 同じフォルダに `ファイル名_文字起こし.txt` が生成される

### 方法2: コマンドライン実行
```bash
# 単一ファイル処理
python whisper_transcription.py "音声ファイル.mp4"

# 複数ファイル処理  
python whisper_transcription.py "ファイル1.mp4" "ファイル2.wav"

# モデル指定（小さなモデルで高速処理）
python whisper_transcription.py "音声ファイル.mp4" --model medium

# CPU使用強制（GPU利用不可の場合）
python whisper_transcription.py "音声ファイル.mp4" --device cpu

# 高度なオプション
python whisper_transcription.py "音声ファイル.mp4" --model large-v3 --beam-size 5 --device auto
```

## ⚙️ 設定オプション

### モデルサイズ（--model）
| モデル | サイズ | 処理速度 | 精度 | 推奨用途 |
|--------|--------|----------|------|----------|
| tiny | 最小 | 最高速 | 低 | テスト・簡単な音声 |
| base | 小 | 高速 | 普通 | 一般的な音声 |
| small | 中 | 普通 | 良好 | バランス重視 |
| medium | 大 | やや低速 | 高 | 高品質音声 |
| large-v3 | 最大 | 低速 | 最高 | 最高品質（デフォルト） |

### デバイス選択（--device）
- `auto`: GPU利用可能なら自動選択（推奨）
- `cuda`: GPU強制使用
- `cpu`: CPU強制使用

### その他のオプション
- `--beam-size`: ビームサーチサイズ（1-10、デフォルト:5）
- `--no-vad`: 音声活動検出フィルタを無効化

##  出力ファイル形式

生成されるテキストファイルには以下の情報が含まれます：

```
# Whisper文字起こし結果
# 元ファイル: sample.mp4
# モデル: large-v3
# 検出言語: ja (確率: 0.99)
# 音声長: 120.50秒
# 処理日時: 2025-09-28 15:30:45

============================================================

[00:00:00.000 -> 00:00:03.240] こんにちは、今日はWhisperの使い方について説明します。
[00:00:03.240 -> 00:00:07.580] まず最初に、音声ファイルを準備する必要があります。
[00:00:07.580 -> 00:00:12.100] ドラッグアンドドロップで簡単に処理できるのが特徴です。

============================================================
# 総セグメント数: 3
```

## 🔧 トラブルシューティング

### よくある問題と解決方法

#### 1. "Pythonが見つかりません" エラー
```
 エラー: Pythonがインストールされていません。
```
**解決方法**: 
- Python公式サイトからPythonをインストール
- インストール時に「Add Python to PATH」にチェック

#### 2. "faster-whisperライブラリが見つかりません" エラー  
```
️ faster-whisperライブラリが見つかりません。
```
**解決方法**:
- batファイルが自動インストールを試行
- 手動の場合: `pip install faster-whisper`

#### 3. GPU関連エラー
```
GPU使用に失敗: CUDA not available
```
**解決方法**:
- 自動的にCPUモードに切り替わります
- GPU使用したい場合はCUDA環境をセットアップ

#### 4. メモリ不足エラー
```
Out of memory error
```
**解決方法**:
- より小さなモデルを使用: `--model medium` または `--model small`
- CPUモードを使用: `--device cpu`

#### 5. 音声ファイルが認識されない
```
 サポートされていないファイル形式
```
**解決方法**:
- 対応形式を確認（MP3, MP4, WAV等）
- ffmpeg等で変換


### 処理時間の目安
| 音声長 | GPU (large-v3) | CPU (large-v3) | CPU (medium) |
|--------|----------------|----------------|--------------|
| 1分 | 10-20秒 | 2-5分 | 1-3分 |
| 10分 | 1-3分 | 20-50分 | 10-30分 |
| 60分 | 5-15分 | 2-5時間 | 1-3時間 |

---
