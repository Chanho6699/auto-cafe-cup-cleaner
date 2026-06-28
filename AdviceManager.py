"""Hardware controller for Auto Cup Cleaner.

원본 보고서의 AdviceManager.py 구조를 유지하면서, GitHub/PC 환경에서도 코드가
열리도록 RPi.GPIO가 없는 경우 Mock GPIO로 대체했습니다.
실제 하드웨어 제어는 Raspberry Pi에서 RPi.GPIO 설치 후 실행해야 합니다.
"""

import time

try:
    import RPi.GPIO as GPIO  # type: ignore
    GPIO_AVAILABLE = True
except (ImportError, RuntimeError):
    GPIO_AVAILABLE = False

    class MockGPIO:
        BCM = "BCM"
        OUT = "OUT"
        IN = "IN"

        @staticmethod
        def setmode(mode):
            print(f"[MOCK GPIO] setmode({mode})")

        @staticmethod
        def setwarnings(flag):
            print(f"[MOCK GPIO] setwarnings({flag})")

        @staticmethod
        def setup(pin, mode):
            print(f"[MOCK GPIO] setup(pin={pin}, mode={mode})")

        @staticmethod
        def output(pin, value):
            print(f"[MOCK GPIO] output(pin={pin}, value={value})")

        @staticmethod
        def input(pin):
            return 0

        @staticmethod
        def cleanup():
            print("[MOCK GPIO] cleanup()")

        class PWM:
            def __init__(self, pin, frequency):
                self.pin = pin
                self.frequency = frequency
                print(f"[MOCK GPIO] PWM(pin={pin}, frequency={frequency})")

            def start(self, duty):
                print(f"[MOCK GPIO] PWM.start(duty={duty})")

            def ChangeDutyCycle(self, duty):
                print(f"[MOCK GPIO] PWM.ChangeDutyCycle(duty={duty})")

            def stop(self):
                print("[MOCK GPIO] PWM.stop()")

    GPIO = MockGPIO()


# LED 담당 코드
on = 1
off = 0

# 초음파 센서 핀
trig = 20
echo = 16

# LED 핀
onLED = 5      # 정상 작동 LED, 녹색
stopLED = 6    # 작동 정지 LED, 빨강
runLED = 13     # 현재 작업중 표시 LED, 파랑

# 서보모터 핀
SERVO_PIN = 17

# 연속 회전 서보용 duty 값
DUTY_STOP = 7.5
DUTY_CW = 6.0
DUTY_CCW = 9.0

# 회전 시간. 실제 제작물 상태에 맞게 보정 필요.
T120 = 0.60
T90 = 0.85


GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(trig, GPIO.OUT)
GPIO.setup(echo, GPIO.IN)
GPIO.setup(onLED, GPIO.OUT)
GPIO.setup(stopLED, GPIO.OUT)
GPIO.setup(runLED, GPIO.OUT)
GPIO.setup(SERVO_PIN, GPIO.OUT)

pwm = GPIO.PWM(SERVO_PIN, 50)  # 50Hz
pwm.start(0)


def ledControl(pin, order):
    """해당 핀의 LED를 on/off 한다."""
    GPIO.output(pin, order)


def measureDistance(trig_pin=trig, echo_pin=echo, timeout=0.03):
    """초음파 센서로 물체와의 거리를 cm 단위로 계산한다.

    원본 로직은 echo 신호를 무한 대기하므로, GitHub 정리본에서는 센서 오류 시
    멈추지 않도록 timeout을 추가했다.
    """
    time.sleep(0.2)

    # 초음파 트리거: 10us 이상 HIGH
    GPIO.output(trig_pin, 0)
    time.sleep(0.000002)
    GPIO.output(trig_pin, 1)
    time.sleep(0.00001)
    GPIO.output(trig_pin, 0)

    wait_start = time.time()
    while GPIO.input(echo_pin) == 0:
        if time.time() - wait_start > timeout:
            return float("inf")

    pulse_start = time.time()
    while GPIO.input(echo_pin) == 1:
        if time.time() - pulse_start > timeout:
            return float("inf")

    pulse_end = time.time()
    pulse_duration = pulse_end - pulse_start
    return pulse_duration * 340 * 100 / 2


def rotate(duty, duration):
    """지정한 duty로 duration초 동안 회전."""
    pwm.ChangeDutyCycle(duty)
    time.sleep(duration)
    pwm.ChangeDutyCycle(DUTY_STOP)
    time.sleep(0.3)


def motorRun():
    """컵 내용물 배출 -> 컵 수거 -> 원위치 복귀 순서로 1회 동작."""
    # 1) 처음상태에서 +120도까지: 컵의 내용물 버리기
    rotate(DUTY_CW, T120)
    time.sleep(3)

    rotate(DUTY_CCW, 0.30)
    time.sleep(0.5)

    # 2) 반대 방향으로 90도 돌며 컵을 수거함에 버리기
    rotate(DUTY_CCW, 0.70)
    time.sleep(2)

    # 3) 처음상태로 돌아오기
    rotate(DUTY_CW, T120)
    time.sleep(0.5)


def cleanup():
    """프로그램 종료 시 GPIO 정리."""
    try:
        pwm.ChangeDutyCycle(DUTY_STOP)
        pwm.stop()
    finally:
        GPIO.cleanup()
