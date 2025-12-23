import google.generativeai as genai
import os
from dotenv import load_dotenv

# .envファイルから環境変数を読み込む
load_dotenv()

# APIキーを設定
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEYが.envファイルに見つかりません。")
    genai.configure(api_key=api_key)

    print("利用可能なモデルのうち、コンテンツ生成（画像解析を含む）をサポートしているもの:")
    # モデルのリストを取得して表示
    for m in genai.list_models():
      if 'generateContent' in m.supported_generation_methods:
        print(f"- {m.name}")

except Exception as e:
    print(f"モデルのリスト取得中にエラーが発生しました: {e}")
