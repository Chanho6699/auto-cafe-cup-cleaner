"""Main controller loop for Auto Cup Cleaner.

초음파 센서로 컵을 감지하면 LED를 켜고, 서보모터를 작동시킨 뒤,
수거된 컵 개수를 MQTT cup 토픽으로 publish한다.
"""

import os
import time

import AdviceManager
import mqttio

DETECT_DISTANCE_CM = float(os.getenv("DETECT_DISTANCE_CM", "5"))
SLEEP_SECONDS = float(os.getenv("LOOP_SLEEP_SECONDS", "1"))


def run():
    cup = 0

    # on 상태를 나타내는 LED on
    AdviceManager.ledControl(AdviceManager.onLED, AdviceManager.on)
    AdviceManager.ledControl(AdviceManager.stopLED, AdviceManager.off)

    print("[MAIN] Auto Cup Cleaner started")
    print(f"[MAIN] detection distance: {DETECT_DISTANCE_CM}cm")

    while True:
        if mqttio.runFlag:
            distance = AdviceManager.measureDistance(AdviceManager.trig, AdviceManager.echo)
            print(f"[MAIN] distance={distance:.2f}cm")

            # 물체와의 거리가 5cm 이하일 경우 컵이 놓인 것으로 판단
            if distance <= DETECT_DISTANCE_CM:
                AdviceManager.ledControl(AdviceManager.runLED, AdviceManager.on)
                time.sleep(1)

                AdviceManager.motorRun()

                time.sleep(1)
                cup += 1
                mqttio.client.publish("cup", str(cup))
                print(f"[MAIN] cup count published: {cup}")

                AdviceManager.ledControl(AdviceManager.runLED, AdviceManager.off)
            else:
                time.sleep(SLEEP_SECONDS)
        else:
            time.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n[MAIN] stopped by user")
    finally:
        AdviceManager.cleanup()
