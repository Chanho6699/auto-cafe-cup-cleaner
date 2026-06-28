# Trouble Shooting

## 1. 웹페이지에서 MQTT 연결이 되지 않는 경우

### 증상
관리자 화면 로그에 연결 실패가 표시되거나 `connected!`가 출력되지 않는다.

### 원인
브라우저의 Paho MQTT는 일반 MQTT 포트 1883이 아니라 WebSocket 포트가 필요하다.

### 해결
Mosquitto에 WebSocket listener를 추가한다.

```conf
listener 9001
protocol websockets
```

## 2. 카메라를 열 수 없는 경우

### 증상
`[ERROR] 카메라를 열 수 없습니다.` 메시지가 출력된다.

### 확인
```bash
ls /dev/video*
```

### 해결
USB 카메라 연결 상태를 확인하고, OpenCV 또는 시스템 카메라 패키지를 설치한다.

```bash
sudo apt install -y python3-opencv
```

## 3. 초음파 센서 측정 중 프로그램이 멈추는 경우

### 원인
echo 신호가 정상적으로 들어오지 않으면 원본 코드의 while문이 계속 대기할 수 있다.

### 해결
정리본에서는 `measureDistance()`에 timeout을 추가했다. 계속 `inf`가 출력된다면 trig/echo 배선과 전원 연결을 확인한다.

## 4. 서보모터 각도가 맞지 않는 경우

### 원인
MG996R 연속 회전 서보의 duty 값과 회전 시간은 제품과 전원 상태에 따라 달라질 수 있다.

### 해결
`AdviceManager.py`의 값을 실제 장치에 맞게 보정한다.

```python
DUTY_STOP = 7.5
DUTY_CW = 6.0
DUTY_CCW = 9.0
T120 = 0.60
```

## 5. GitHub에 올릴 때 주의할 점

- 관리자 ID/PW를 코드에 직접 넣지 않는다.
- `.env` 파일은 `.gitignore`에 포함되어 있으므로 올리지 않는다.
- 실제 촬영 이미지 `static/image.jpg`는 GitHub에 올리지 않는다.
