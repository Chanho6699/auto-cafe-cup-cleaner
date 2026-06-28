"""Flask web server for Auto Cup Cleaner.

- /          : manager login page
- /manager   : manager dashboard after login
- /showimage : capture current bin image and show it in a new page
"""

import os
import time
from flask import Flask, render_template, request, url_for

from camera import takePicture

app = Flask(__name__)
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0

# GitHub에 개인정보를 하드코딩하지 않기 위해 환경 변수로 분리했습니다.
# 라즈베리파이에서 실행할 때 필요하면 아래 환경 변수를 설정하세요.
MANAGER_ID = os.getenv("ACC_MANAGER_ID", "admin")
MANAGER_PASSWORD = os.getenv("ACC_MANAGER_PASSWORD", "1111")
MQTT_WS_PORT = os.getenv("MQTT_WS_PORT", "9001")


@app.route("/")
def index():
    """초기 로그인 화면."""
    return render_template("index.html", msg="")


@app.route("/manager", methods=["POST"])
def login():
    """관리자 로그인 처리."""
    input_id = request.form.get("ID", "")
    input_password = request.form.get("PASSWORD", "")

    if MANAGER_ID == input_id and MANAGER_PASSWORD == input_password:
        return render_template("manager.html", port=MQTT_WS_PORT)

    return render_template("index.html", msg="올바르지 않은 회원정보!")


@app.route("/showimage")
def showimage():
    """수거함 사진을 촬영하고 결과 페이지를 연다."""
    image = takePicture()
    if image is None:
        print("[ERROR] image 객체가 None : app.py")

    # 브라우저 캐시 방지를 위해 query string에 현재 시각을 붙입니다.
    image_url = url_for("static", filename="image.jpg") + f"?t={int(time.time())}"
    return render_template("showImage.html", fname=image_url)


if __name__ == "__main__":
    flask_port = int(os.getenv("FLASK_PORT", "8080"))
    app.run(host="0.0.0.0", port=flask_port, debug=True)
