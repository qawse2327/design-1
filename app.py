from flask import Flask, render_template, request, jsonify
from fashn_tryon import run_tryon
import os, base64
from PIL import Image
from io import BytesIO

app = Flask(__name__)

TOP_DIR = "static/tops"
BOTTOM_DIR = "static/bottoms"
OUTFIT_DIR = "static/outfits"
USER_IMG = "static/user.jpg"
RESULT_DIR = "static/results"
os.makedirs(RESULT_DIR, exist_ok=True)

@app.route("/")
def index():
    tops = [f"{TOP_DIR}/{f}" for f in os.listdir(TOP_DIR)]
    bottoms = [f"{BOTTOM_DIR}/{f}" for f in os.listdir(BOTTOM_DIR)]
    return render_template("index.html", tops=tops, bottoms=bottoms)

# ✅ 회전 제거 – EXIF도 무시, 원본 그대로 저장
@app.route("/upload", methods=["POST"])
def upload():
    data = request.get_json()
    img_data = data.get("image")
    header, encoded = img_data.split(",", 1)
    decoded = base64.b64decode(encoded)

    img = Image.open(BytesIO(decoded)).convert("RGB")  # 그냥 그대로
    img.save(USER_IMG, "JPEG", quality=95)  # 회전 X
    return jsonify({"success": True})

@app.route("/tryon", methods=["POST"])
def tryon():
    data = request.get_json()
    top = data.get("top")
    bottom = data.get("bottom")
    mode = data.get("mode")

    result_path = None
    if mode == "top":
        result_path = run_tryon(USER_IMG, top, "result_top.jpg")
    elif mode == "bottom":
        result_path = run_tryon(USER_IMG, bottom, "result_bottom.jpg")
    elif mode == "both":
        top_num = os.path.basename(top).replace("top", "").split(".")[0]
        bottom_num = os.path.basename(bottom).replace("bottom", "").split(".")[0]
        outfit = f"static/outfits/set_{top_num}_{bottom_num}.png"
        result_path = run_tryon(USER_IMG, outfit, f"result_set_{top_num}_{bottom_num}.jpg")

    return jsonify({"result": result_path})

if __name__ == "__main__":
    app.run(debug=True)
