let client = null;              // MQTT 클라이언트 객체
let connectionFlag = false;     // 연결 상태

// 클라이언트 id 랜덤 생성
const CLIENT_ID = "client-" + Math.floor((1 + Math.random()) * 0x10000000000).toString(16);

function appendLog(message) {
    const log = document.getElementById("log");
    if (log) {
        log.innerHTML += `<span>${message}</span><br>`;
    }
}

// 브로커에 접속하는 함수
function connect() {
    if (connectionFlag === true) {
        return;
    }

    const ip = document.getElementById("ip").innerHTML;
    const port = document.getElementById("port").innerHTML;

    appendLog(`브로커에 접속 : ${port}포트`);
    appendLog(`사용자 ID: ${CLIENT_ID}`);

    client = new Paho.MQTT.Client(ip, Number(port), CLIENT_ID);

    client.onConnectionLost = onConnectionLost;
    client.onMessageArrived = onMessageArrived;
    client.connect({
        onSuccess: onConnect,
        onFailure: function (error) {
            appendLog(`연결 실패: ${error.errorMessage}`);
            connectionFlag = false;
        }
    });
}

// 브로커에 접속 성공 시 호출되는 함수
function onConnect() {
    appendLog("connected!");
    connectionFlag = true;

    // 연결 완료 시 컵의 개수 토픽 구독 신청
    subscribe("cup");
}

function subscribe(topic) {
    if (connectionFlag !== true) {
        alert("연결되지 않았음!");
        appendLog("연결실패");
        return false;
    }

    appendLog(`구독신청: ${topic}`);
    client.subscribe(topic);
    return true;
}

// 메시지 발송 함수
function publish(topic, msg) {
    if (connectionFlag !== true) {
        alert("연결되지 않았음!");
        appendLog("연결실패");
        return false;
    }

    client.send(topic, msg, 0, false);
    appendLog(`발송된 명령: ${topic}->${msg}`);
    return true;
}

// 접속이 끊어졌을 때 호출되는 함수
function onConnectionLost(responseObject) {
    appendLog("오류: 접속 끊어짐");
    if (responseObject.errorCode !== 0) {
        appendLog(`오류: ${responseObject.errorCode}`);
    }
    connectionFlag = false;
}

// 메시지 수신 시 호출되는 함수
function onMessageArrived(msg) {
    console.log("onMessageArrived: " + msg.payloadString);
    appendLog(`${msg.destinationName} -> ${msg.payloadString}`);

    const cup = document.getElementById("cup");
    cup.innerHTML = msg.payloadString;
}

// 클릭에 따라 로그를 숨기고 보여주는 함수
function logState() {
    const log = document.getElementById("log");
    if (!log) {
        return;
    }

    if (log.style.display === "none") {
        log.style.display = "inline-block";
    } else {
        log.style.display = "none";
    }
}
