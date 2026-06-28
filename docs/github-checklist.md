# GitHub Upload Checklist

## 1. 저장소 이름 추천

```text
auto-cup-cleaner
```

## 2. GitHub Repository Description

```text
Raspberry Pi, MQTT, Flask 기반의 일회용 컵 자동 정리 시스템
```

## 3. Topics

```text
raspberry-pi
flask
mqtt
iot
opencv
python
hardware
smart-system
```

## 4. 처음 업로드 명령어

```bash
git init
git add .
git commit -m "Initial commit: add auto cup cleaner"
git branch -M main
git remote add origin https://github.com/본인아이디/auto-cup-cleaner.git
git push -u origin main
```

## 5. 업로드 전 확인

```bash
python -m py_compile app.py camera.py AdviceManager.py mqttio.py main.py
```

라즈베리파이가 아닌 PC에서는 `AdviceManager.py`가 Mock GPIO로 동작하므로 문법 확인이 가능합니다.
