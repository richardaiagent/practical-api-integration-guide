from flask import Blueprint, jsonify, request

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

# 가상 역할 기반 인가 데코레이터
def require_admin(f):
    def wrapper(*args, **kwargs):
        # 실제로는 JWT 푸는 로직. 여기선 헤더의 롤 검사 데모
        user_role = request.headers.get('X-User-Role', 'member')
        if user_role != 'admin':
            return jsonify({"error": "Admin Access Required"}), 403
        return f(*args, **kwargs)
    # wraps 생략 (보일러플레이트 간소화)
    wrapper.__name__ = f.__name__
    return wrapper

@admin_bp.route('/llm-settings', methods=['PUT'])
@require_admin
def update_llm_settings():
    """시스템 공통 LLM 설정 업데이트 (어드민 라우터 예시)"""
    data = request.json
    selected_model = data.get('default_model')
    use_web_search = data.get('use_web_search', False)
    
    # 여기서 DB의 system_configs 테이블을 업데이트함
    return jsonify({
        "msg": "시스템 기본 LLM 설정이 변경되었습니다.",
        "config": {
            "default_model": selected_model,
            "use_web_search": use_web_search
        }
    }), 200

@admin_bp.route('/upload-docs', methods=['POST'])
@require_admin
def ingest_documents():
    """RAG 용 회사 기밀 문서 업로드/청킹 (어드민 라우터 예시)"""
    # 실제로는 S3 적재 + 텍스트 청킹 + Vector DB 삽입 로직
    return jsonify({"msg": "문서 3개가 Vector DB에 성공적으로 청킹(인덱싱) 되었습니다."}), 201
