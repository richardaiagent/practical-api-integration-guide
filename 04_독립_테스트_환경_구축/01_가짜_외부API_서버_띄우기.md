# 01. 가짜 외부 API (Mock Server) 띄우기

비동기 연동 테스트를 할 때, 실제 유료 외부 API(예: OpenAI API)를 쏘지 않고도 타임아웃, 지연(Latency), 에러 처리를 검증하려면 **로컬에 띄운 Mock 서버**가 필수적입니다.

## 1. Mock Server 구조 (`05_단계별_실전_소스코드/mock_server/` 참조)
Python의 내장 `http.server` 또는 초경량 `FastAPI`/`Flask`를 씁니다.

```python
# dummy_server.py
from flask import Flask, jsonify
import time
import random

app = Flask(__name__)

@app.route('/mock/ai/generate', methods=['POST'])
def mock_generate():
    # 1. 10% 확률로 500 에러를 뿜음 (에러/보상 트랜잭션 테스트용)
    if random.random() < 0.1:
        return jsonify({"error": "Internal Server Error"}), 500
        
    # 2. 3~6초 무작위 딜레이 (Timeout 및 비동기 워커 대기 테스트용)
    time.sleep(random.randint(3, 6))
    
    return jsonify({
        "status": "success",
        "result": "이것은 가짜 AI가 생성한 텍스트입니다."
    }), 200

if __name__ == '__main__':
    app.run(port=8080) # 백엔드(5001)과 충돌하지 않게 8080 포트 사용
```

## 2. 활용 방법
1. 터미널을 열고 `python dummy_server.py` 로 실행합니다.
2. 우리 진짜 백엔드(oursaas-api)의 로직에서 호출 URL을 `http://localhost:8080/mock/ai/generate` 로 바꿉니다.
3. Postman에서 우리 백엔드를 찌르면, 백엔드는 포트 8080의 가짜 서버를 찌르고 3초 대기한 뒤 결과를 받아줍니다. 이를 통해 안전한 인하우스 단위 테스트(Unit/E2E Test)를 진행할 수 있습니다.
