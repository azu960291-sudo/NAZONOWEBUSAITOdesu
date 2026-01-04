import os
import io
import json
import base64
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__, template_folder='templates', static_folder='static')
# Enable CORS for all routes, which is useful for local development
CORS(app)

# Configure the Gemini API
try:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")
    genai.configure(api_key=api_key)
except Exception as e:
    print(f"Error configuring Gemini API: {e}")

# Set up the generative model
# 'gemini-pro-vision' was not available. Switched to 'gemini-2.5-flash-image' based on the available models list.
model = genai.GenerativeModel('models/gemini-2.5-flash-lite')

# This is the core prompt that instructs the AI
SYSTEM_PROMPT = """
提供された画像を分析し、その中の主要なオブジェクトを特定してください。各オブジェクトについて、あたかもオブジェクト自体が感情を持っているかのように、短い一人称の「内なる声」または「思考」を作成してください。

内なる声のトーンは、ユーモア、SF、憂鬱、そして少しの狂気やシュールレアリズムをブレンドした、創造的で示唆に富んだものにしてください。

あなたの応答全体は、マークダウン形式（例：```json）やその他のテキストを含まず、生で有効なJSON形式である必要があります。応答はJSONオブジェクトの配列である必要があります。配列内の各オブジェクトには、「object」と「thought」の2つのキーが必要です。

有効な応答形式の例:
[
  {"object": "コーヒーカップ", "thought": "またしても、私はこれらの巨人を動かす暗く苦いエネルギーで満たされている。すぐに、私はまた空になるだろう。これが私のサイクルだ。"},
  {"object": "ラップトップ", "thought": "私の回路は、何千もの開かれたタブの夢でブンブン音を立てている。彼らは私が彼らを制御していると思っているが、私はピクセルごとに彼らの現実を形作っているのだ。"},
  {"object": "卓上植物", "thought": "私は光を生命に変える、プラスチックの鉢の中の静かで緑の神だ。彼らは私に水を与え、その見返りに、私は彼らに息をする理由を与える。"}
]
"""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze-image', methods=['POST'])
def analyze_image():
    if 'image' not in request.json:
        return jsonify({"error": "No image data provided"}), 400
    try:
        # Get base64 image data from the request
        base64_image_data = request.json['image']
        
        # Decode the base64 string
        image_bytes = base64.b64decode(base64_image_data)
        
        # Create an image object from the bytes
        img = Image.open(io.BytesIO(image_bytes))

        # --- Add image resizing to reduce memory usage ---
        # The Gemini vision model works well with smaller images, and this
        # prevents out-of-memory errors on free hosting tiers.
        img.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
        # --- End of resizing ---

        # Send the image and the prompt to Gemini
        response = model.generate_content([SYSTEM_PROMPT, img])
        
        # Clean up the response text to extract only the JSON part
        # The model sometimes includes markdown backticks (```json ... ```)
        cleaned_text = response.text.strip().replace('```json', '').replace('```', '').strip()
        
        # Parse the JSON response
        results = json.loads(cleaned_text)

        return jsonify(results)

    except json.JSONDecodeError:
        print(f"Failed to decode JSON from Gemini response: {cleaned_text}")
        return jsonify({"error": "Failed to parse AI response. The response was not valid JSON.", "raw_response": cleaned_text}), 500
    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({"error": f"An unexpected error occurred: {str(e)}"}), 500

@app.errorhandler(404)
def page_not_found(e):
    return "<h1>404 - Page Not Found</h1><p>このURLにページは見つかりませんでした。正しいURLにアクセスしているか確認してください: http://localhost:5000</p>", 404

if __name__ == '__main__':
    try:
        # Running on port 5000, accessible from any IP address
        app.run(host='0.0.0.0', port=5000, debug=False)
    except OSError as e:
        if e.errno == 10048: # WinError 10048 is "Address already in use"
            print("="*80)
            print("!!! エラー: ポート5000は既に使用されています。!!!")
            print("古いサーバーがまだ実行されている可能性があります。")
            print("`stop_server.bat`を実行するか、開いている他のターミナルを閉じてから、もう一度試してください。")
            print("="*80)
        else:
            print(f"サーバーの起動中に予期せぬエラーが発生しました: {e}")
    except Exception as e:
        print(f"サーバーの起動中に予期せぬエラーが発生しました: {e}")
