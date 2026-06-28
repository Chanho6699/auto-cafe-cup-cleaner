# Auto Cup Cleaner

라즈베리파이 기반의 일회용 컵 정리 시스템입니다. 초음파 센서로 컵을 감지하고, 서보모터로 컵의 내용물을 먼저 비운 뒤 컵을 수거함으로 넘깁니다. 관리자 웹페이지에서는 현재 수거된 컵 개수, 기기 작동 상태, 수거함 사진을 확인할 수 있습니다.

> 이 저장소는 기존 코드 파일을 잃어버린 뒤, 미니프로젝트 결과 보고서에 남아 있던 코드와 구조를 기준으로 복원한 GitHub 정리본입니다.

## 1. 프로젝트 목적

카페나 학교 공간에서 내용물이 남은 일회용 컵이 방치되는 문제를 줄이기 위해 만든 자동 컵 정리 시스템입니다. 컵 감지, 내용물 배출, 컵 수거, 관리자 모니터링을 하나의 흐름으로 구성했습니다.

## 2. 주요 기능

- 초음파 센서로 컵 감지
- LED로 기기 상태 표시
  - 녹색 LED: 정상 작동
  - 빨간 LED: 작동 정지
  - 파란 LED: 컵 처리 중
- MG996R 서보모터로 컵 받침 회전
- MQTT로 기기 작동/정지 제어
- MQTT로 수거된 컵 개수 전송
- Flask 관리자 웹페이지 제공
- USB 카메라로 수거함 상태 촬영

## 3. 사용 기술

| 구분 | 기술 |
|---|---|
| 제어 보드 | Raspberry Pi 4 |
| 센서/액추에이터 | 초음파 센서, LED, MG996R 서보모터, USB 카메라 |
| Backend | Python, Flask |
| Hardware Control | RPi.GPIO |
| Communication | MQTT, Paho MQTT |
| Frontend | HTML, CSS, JavaScript |
| Camera | OpenCV |

## 4. 하드웨어 핀 구성

| 장치 | GPIO |
|---|---:|
| 정상 작동 LED, 녹색 | GPIO5 |
| 작동 정지 LED, 빨강 | GPIO6 |
| 작업 중 LED, 파랑 | GPIO13 |
| 초음파 센서 trig | GPIO20 |
| 초음파 센서 echo | GPIO16 |
| 서보모터 MG996R | GPIO17 |

## 5. 프로젝트 구조

```text
auto-cup-cleaner/
├── app.py                    # Flask 웹 서버
├── camera.py                 # USB 카메라 촬영 기능
├── AdviceManager.py          # LED, 초음파 센서, 서보모터 제어
├── mqttio.py                 # Raspberry Pi MQTT 구독/상태 제어
├── main.py                   # 컵 감지 및 장치 동작 메인 루프
├── requirements.txt
├── templates/
│   ├── index.html            # 관리자 로그인 화면
│   ├── manager.html          # 관리자 대시보드
│   └── showImage.html        # 촬영 이미지 표시 화면
├── static/
│   ├── indexStyle.css
│   ├── managerStyle.css
│   └── mqttio.js             # 웹 MQTT 제어 코드
└── docs/
    ├── wiring.md
    ├── mosquitto-websocket.conf
    ├── trouble-shooting.md
    └── github-checklist.md
```

## 6. 실행 방법

### 6.1 Python 가상환경 생성

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell에서는 다음처럼 활성화합니다.

```powershell
.\venv\Scripts\activate
```

### 6.2 Raspberry Pi GPIO 패키지 설치

라즈베리파이에서는 다음 패키지가 필요할 수 있습니다.

```bash
sudo apt update
sudo apt install -y python3-rpi.gpio python3-opencv mosquitto mosquitto-clients
```

### 6.3 Mosquitto WebSocket 설정

관리자 웹페이지의 JavaScript는 WebSocket MQTT 포트 `9001`로 접속하고, 라즈베리파이의 Python 코드는 일반 MQTT 포트 `1883`으로 접속합니다. `docs/mosquitto-websocket.conf` 예시를 참고하세요.

```bash
sudo cp docs/mosquitto-websocket.conf /etc/mosquitto/conf.d/websocket.conf
sudo systemctl restart mosquitto
```

### 6.4 환경 변수 설정

```bash
export ACC_MANAGER_ID=admin
export ACC_MANAGER_PASSWORD=1111
export MQTT_HOST=localhost
export MQTT_PORT=1883
export MQTT_WS_PORT=9001
```

### 6.5 웹 서버 실행

```bash
python app.py
```

브라우저에서 접속합니다.

```text
http://라즈베리파이_IP:8080
```

### 6.6 장치 제어 루프 실행

다른 터미널에서 실행합니다.

```bash
python main.py
```

## 7. 동작 흐름

```text
컵이 초음파 센서 앞에 놓임
        ↓
거리 5cm 이하 감지
        ↓
파란 LED 점등
        ↓
서보모터 회전으로 내용물 배출
        ↓
반대 방향 회전으로 컵 수거함에 배출
        ↓
컵 개수 +1
        ↓
MQTT cup 토픽으로 컵 개수 전송
        ↓
관리자 웹페이지의 컵 개수 갱신
```

## 8. MQTT 토픽

| 토픽 | 방향 | 값 | 설명 |
|---|---|---|---|
| `state` | Web → Raspberry Pi | `1` 또는 `0` | 기기 작동/정지 제어 |
| `cup` | Raspberry Pi → Web | 숫자 | 현재까지 수거된 컵 개수 |

## 9. 복원하면서 정리한 부분

- 보고서에 있던 파일명과 역할을 유지했습니다.
- GitHub 공개 저장소에 개인정보가 직접 올라가지 않도록 관리자 ID/PW를 환경 변수로 분리했습니다.
- `RPi.GPIO`가 없는 PC에서도 코드를 열어볼 수 있도록 Mock GPIO를 추가했습니다.
- 초음파 센서 echo 대기에서 무한 루프가 발생하지 않도록 timeout을 추가했습니다.
- Flask 템플릿 경로와 `url_for()` 사용 방식으로 정리했습니다.

## 10. 향후 개선점

- 컵 감지 오작동 방지를 위한 거리 측정 평균값 적용
- 관리자 로그인 보안 강화
- 수거함 사진 자동 갱신
- 처리 중 중복 감지 방지 로직 추가
- 컵 내용물 유무를 판단하는 카메라/무게 센서 추가
- React 또는 모바일 앱 기반 대시보드로 확장
```
