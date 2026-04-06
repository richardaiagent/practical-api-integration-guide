import os
from flask import Flask, jsonify
from flask_cors import CORS
import redis

# API Blueprints
from api.admin import admin_bp
from api.user import user_bp

app = Flask(__name__)
CORS(app) # 프론트엔드 연동을 위한 CORS 허용

# 블루프린트 라우터 등록 (09장: 사용자/어드민 분리 아키텍처 적용)
app.register_blueprint(admin_bp)
app.register_blueprint(user_bp)

# DB 설정 (docker-compose 로 띄운 postgres 에 연결)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'postgresql://ai_user:ai_password@localhost:5432/saas_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Redis 설정
redis_client = redis.Redis(host='localhost', port=6379, db=0)

@app.route('/health', methods=['GET'])
def health_check():
    """서버 상태와 DB/Redis 연동 확인 API"""
    try:
        redis_ping = redis_client.ping()
        return jsonify({
            "status": "ok",
            "message": "Lite AI Backend is up and running!",
            "redis_connected": redis_ping
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "reason": str(e)}), 500

if __name__ == '__main__':
    print("🚀 [Lite AI Backend] Starting with 'uv' package manager...")
    app.run(host='0.0.0.0', port=5000, debug=True)
