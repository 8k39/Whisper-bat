import sys
import time
import os
import argparse
from pathlib import Path
from typing import List, Optional, Tuple
from faster_whisper import WhisperModel
from faster_whisper.transcribe import Segment

# サポートする音声/動画ファイル形式
SUPPORTED_EXTENSIONS = {
    '.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a',  # 音声
    '.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'  # 動画
}

class WhisperTranscriber:
    """Whisper文字起こしクラス"""
    
    def __init__(self, model_size: str = "large-v3", device: str = "auto", 
                 beam_size: int = 5, vad_filter: bool = True):
        """
        初期化
        
        Args:
            model_size: モデルサイズ ("tiny", "base", "small", "medium", "large-v3")
            device: 使用デバイス ("auto", "cpu", "cuda")
            beam_size: ビームサーチサイズ
            vad_filter: 音声活動検出フィルタの使用
        """
        self.model_size = model_size
        self.device = device
        self.beam_size = beam_size
        self.vad_filter = vad_filter
        self.model: Optional[WhisperModel] = None
        
    def load_model(self) -> bool:
        """モデルをロード"""
        try:
            print(f"'{self.model_size}'モデルをロードしています...（初回は時間がかかります）")
            
            if self.device == "auto":
                # GPU利用可能性を自動判定
                try:
                    self.model = WhisperModel(self.model_size, device="cuda", compute_type="float16")
                    print("GPU(CUDA)を使用してモデルをロードしました。")
                except Exception as e:
                    print(f"GPU使用に失敗: {e}")
                    print("CPUでモデルをロードします...")
                    self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
                    print("CPU使用でモデルをロードしました。")
            else:
                # 指定されたデバイスを使用
                if self.device == "cuda":
                    try:
                        self.model = WhisperModel(self.model_size, device="cuda", compute_type="float16")
                    except Exception as e:
                        print(f"float16でのロードに失敗: {e}")
                        print("int8_float16で再試行...")
                        self.model = WhisperModel(self.model_size, device="cuda", compute_type="int8_float16")
                else:
                    self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
                    
            print("モデルのロードが完了しました。")
            return True
            
        except Exception as e:
            print(f"モデルのロードに失敗しました: {e}")
            return False
    
    def is_supported_file(self, file_path: Path) -> bool:
        """ファイルがサポート対象かチェック"""
        return file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    
    def generate_output_path(self, input_path: Path, suffix: str = "文字起こし") -> Path:
        """出力ファイルパスを生成"""
        return input_path.parent / f"{input_path.stem}_{suffix}.txt"
    
    def format_timestamp(self, seconds: float) -> str:
        """秒数をHH:MM:SS.mmm形式に変換"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"
    
    def transcribe_file(self, input_path: Path, output_path: Optional[Path] = None) -> bool:
        """単一ファイルの文字起こし"""
        try:
            if not input_path.exists():
                print(f"❌ ファイルが見つかりません: {input_path}")
                return False
            
            if not self.is_supported_file(input_path):
                print(f"❌ サポートされていないファイル形式: {input_path.suffix}")
                print(f"サポート形式: {', '.join(sorted(SUPPORTED_EXTENSIONS))}")
                return False
            
            if output_path is None:
                output_path = self.generate_output_path(input_path)
            
            print(f"\n📄 処理開始: {input_path.name}")
            print(f"📝 出力先: {output_path}")
            
            # 処理時間計測開始
            start_time = time.time()
            
            # 文字起こし実行
            segments, info = self.model.transcribe(
                str(input_path), 
                beam_size=self.beam_size,
                vad_filter=self.vad_filter
            )
            
            print(f"🌍 検出言語: {info.language} (確率: {info.language_probability:.2f})")
            print(f"⏱️ 音声長: {info.duration:.2f}秒")
            
            # 結果をファイルに保存
            with open(output_path, "w", encoding="utf-8") as f:
                # ヘッダー情報
                f.write(f"# Whisper文字起こし結果\n")
                f.write(f"# 元ファイル: {input_path.name}\n")
                f.write(f"# モデル: {self.model_size}\n")
                f.write(f"# 検出言語: {info.language} (確率: {info.language_probability:.2f})\n")
                f.write(f"# 音声長: {info.duration:.2f}秒\n")
                f.write(f"# 処理日時: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"\n{'='*60}\n\n")
                
                # セグメント情報
                segment_count = 0
                for segment in segments:
                    start_ts = self.format_timestamp(segment.start)
                    end_ts = self.format_timestamp(segment.end)
                    text = segment.text.strip()
                    
                    line = f"[{start_ts} -> {end_ts}] {text}\n"
                    f.write(line)
                    print(line.rstrip())  # 進捗表示
                    segment_count += 1
                
                f.write(f"\n{'='*60}\n")
                f.write(f"# 総セグメント数: {segment_count}\n")
            
            # 処理時間計算
            end_time = time.time()
            processing_time = end_time - start_time
            
            print(f"\n✅ 処理完了!")
            print(f"⏱️ 処理時間: {processing_time:.2f}秒 ({processing_time/60:.2f}分)")
            print(f"📁 保存先: {output_path}")
            
            return True
            
        except Exception as e:
            print(f"❌ 処理中にエラーが発生しました: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def transcribe_multiple(self, file_paths: List[Path]) -> Tuple[int, int]:
        """複数ファイルの一括処理"""
        if not self.model:
            if not self.load_model():
                return 0, len(file_paths)
        
        success_count = 0
        total_count = len(file_paths)
        
        print(f"\n🚀 {total_count}個のファイルを処理します...\n")
        
        for i, file_path in enumerate(file_paths, 1):
            print(f"\n{'='*80}")
            print(f"📁 [{i}/{total_count}] {file_path}")
            print(f"{'='*80}")
            
            if self.transcribe_file(file_path):
                success_count += 1
            else:
                print(f"❌ ファイルの処理に失敗しました: {file_path}")
        
        print(f"\n{'='*80}")
        print(f"🎉 処理結果: {success_count}/{total_count} ファイル成功")
        print(f"{'='*80}")
        
        return success_count, total_count


def parse_arguments() -> argparse.Namespace:
    """コマンドライン引数の解析"""
    parser = argparse.ArgumentParser(
        description="Whisper文字起こしツール - 音声/動画ファイルをテキストに変換",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  python whisper_transcription.py audio.mp4                    # 単一ファイル
  python whisper_transcription.py *.mp4                        # 複数ファイル
  python whisper_transcription.py audio.mp4 --model medium     # モデル指定
  python whisper_transcription.py audio.mp4 --device cpu       # CPU使用
        """
    )
    
    parser.add_argument(
        "files", 
        nargs='+', 
        help="処理する音声/動画ファイル（複数指定可能）"
    )
    
    parser.add_argument(
        "--model", 
        default="large-v3",
        choices=["tiny", "base", "small", "medium", "large-v3"],
        help="使用するWhisperモデル (default: large-v3)"
    )
    
    parser.add_argument(
        "--device",
        default="auto", 
        choices=["auto", "cpu", "cuda"],
        help="使用デバイス (default: auto)"
    )
    
    parser.add_argument(
        "--beam-size",
        type=int,
        default=5,
        help="ビームサーチサイズ (default: 5)"
    )
    
    parser.add_argument(
        "--no-vad",
        action="store_true",
        help="音声活動検出(VAD)フィルタを無効化"
    )
    
    return parser.parse_args()


def main():
    """メイン処理"""
    try:
        # 引数解析
        args = parse_arguments()
        
        # ファイルパスのリストを作成
        file_paths = []
        for file_arg in args.files:
            file_path = Path(file_arg)
            if file_path.exists():
                if file_path.is_file():
                    file_paths.append(file_path)
                else:
                    print(f"⚠️  スキップ（ディレクトリ）: {file_path}")
            else:
                print(f"⚠️  ファイルが見つかりません: {file_path}")
        
        if not file_paths:
            print("❌ 処理可能なファイルがありません。")
            sys.exit(1)
        
        # Whisper処理開始
        transcriber = WhisperTranscriber(
            model_size=args.model,
            device=args.device,
            beam_size=args.beam_size,
            vad_filter=not args.no_vad
        )
        
        success_count, total_count = transcriber.transcribe_multiple(file_paths)
        
        if success_count == total_count:
            print("\n🎉 すべてのファイルの処理が完了しました！")
            sys.exit(0)
        else:
            print(f"\n⚠️  {total_count - success_count}個のファイルで処理に失敗しました。")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  処理がユーザーによって中断されました。")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 予期しないエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()