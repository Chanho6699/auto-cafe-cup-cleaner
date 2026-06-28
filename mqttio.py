"""MQTT client for Raspberry Pi controller.

- subscribe: state topic
- publish는 main.py에서 cup topic으로 수행
"""

import os

import paho.mqtt.client as mqtt

import AdviceManager

# 작동 on/off 제어 변수
runFlag = True

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))


def on_connect(client, userdata, flags, reason_code, properties=None):
    """브로커 연결 완료 시 state 토픽 구독."""
    print(f"[MQTT] connected: {reason_code}")
    client.subscribe("state")


def on_message(client, userdata, msg):
    """state 메시지 수신 시 장치 작동/중지 상태 변경."""
    global runFlag

    try:
        state = int(msg.payload.decode("utf-8"))
    except ValueError:
        print(f"[MQTT] invalid payload: {msg.payload!r}")
        return

    if state == 1:
        runFlag = True
        AdviceManager.ledControl(AdviceManager.onLED, AdviceManager.on)
        AdviceManager.ledControl(AdviceManager.stopLED, AdviceManager.off)
        print("[MQTT] state=1, machine running")
    else:
        AdviceManager.ledControl(AdviceManager.onLED, AdviceManager.off)
        AdviceManager.ledControl(AdviceManager.stopLED, AdviceManager.on)
        runFlag = False
        print("[MQTT] state=0, machine stopped")


def create_client():
    """paho-mqtt 1.x/2.x 모두에서 동작하도록 클라이언트 생성."""
    try:
        mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        mqtt_client = mqtt.Client()

    mqtt_client.on_connect = on_connect
    mqtt_client.on_message = on_message
    return mqtt_client


client = create_client()
client.connect(MQTT_HOST, MQTT_PORT)
client.loop_start()
