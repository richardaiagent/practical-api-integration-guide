from flask import Flask, jsonify, request
import time
import random

app = Flask(__name__)

@app.route('/mock/external-api/process', methods=['POST'])
def mock_external_process():
    """가짜 외부 AI/결제망 연동 서버"""
    
    # 1. 10% 확률로 500 에러를 뿜음 (에러/보상 트랜잭션 테스트용)
    if random.random() < 0.1:
        return jsonify({"error": "Internal Server Error", "code": 500}), 500
        
    # 2. 3~6초 무작위 딜레이 (Timeout 및 비동기 워커 대기 테스트용)
    sleep_time = random.randint(3, 6)
    print(f"가짜 서버: {sleep_time}초 동안 연산 딜레이 중...")
    time.sleep(sleep_time)
    
    # 3. 정상 반환
    return jsonify({
        "status": "success",
        "mock_result": "이것은 가짜 외부 서버가 생성한 테스트 응답 데이터입니다.",
        "processed_time_sec": sleep_time
    }), 200

if __name__ == '__main__':
    print("Mock 서버 구동 중... (포트: 8080)")
    # 메인 서버(OurSaaS: 5001)과 충돌하지 않게 8080 사용
    app.run(host='0.0.0.0', port=8080)
