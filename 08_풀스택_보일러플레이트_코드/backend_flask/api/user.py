from flask import Blueprint, jsonify, request

user_bp = Blueprint('user', __name__, url_prefix='/api/user')

def require_auth(f):
    def wrapper(*args, **kwargs):
        # 헤더에 이메일이나 토큰이 없으면 거절
        user_email = request.headers.get('X-User-Email')
        if not user_email:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@user_bp.route('/chat', methods=['POST'])
@require_auth
def send_chat():
    """일반 사용자의 채팅 발송 API"""
    user_email = request.headers.get('X-User-Email')
    message = request.json.get('message')
    
    # 1. DB에서 어드민이 설정해둔 현재 Global LLM 모델 정보 조회
    # 2. PII 마스킹 처리 (06 가이드)
    # 3. 모델(Factory)을 통한 결과 도출
    
    return jsonify({
        "user": user_email,
        "reply": f"[{user_email}] 회원님의 메시지 '{message}' 에 대한 답변입니다."
    }), 200

@user_bp.route('/history', methods=['GET'])
@require_auth
def get_my_history():
    """사용자가 본인의 대화 기록만 조회 (테넌트/유저 격리)"""
    user_email = request.headers.get('X-User-Email')
    return jsonify({
        "msg": "내 대화 기록 조회 완료",
        "data": [{"id": 1, "text": "안녕"}, {"id": 2, "text": "반가워"}]
    }), 200
