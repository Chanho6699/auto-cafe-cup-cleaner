"""Camera helper for Auto Cup Cleaner."""

import time
from pathlib import Path

import cv2

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_IMAGE_PATH = BASE_DIR / "static" / "image.jpg"


def takePicture(save_path: str | Path = DEFAULT_IMAGE_PATH):
    """USB 카메라로 사진을 촬영한 뒤 static/image.jpg에 저장한다.

    Returns:
        OpenCV frame 객체. 촬영 실패 시 None.
    """
    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)

    # 라즈베리파이 V4L 카메라 장치 사용
    camera = cv2.VideoCapture(0, cv2.CAP_V4L)

    if not camera.isOpened():
        print("[ERROR] 카메라를 열 수 없습니다. (takePicture())")
        return None

    # 카메라 버퍼가 준비될 시간을 짧게 둠
    time.sleep(0.2)
    result, frame = camera.read()
    camera.release()

    if not result or frame is None:
        print("[ERROR] 프레임을 읽어오지 못했습니다. (takePicture())")
        return None

    cv2.imwrite(str(save_path), frame)
    return frame
