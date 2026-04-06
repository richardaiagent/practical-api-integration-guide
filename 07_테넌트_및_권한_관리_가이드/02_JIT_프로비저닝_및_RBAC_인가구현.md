# 02. JIT 프로비저닝 및 RBAC 권한 구현

앞서 01번 문서에서 SSO 시스템이 OurSaaS 백엔드 서버에 "우리 회사 직원 맞다"는 증명서(토큰)를 던져주었다고 배웠습니다.
이 때 발생해야 하는 백엔드 API 단독 로직을 구현하는 가이드입니다.

## 1. JIT (Just-In-Time) 프로비저닝
**"로그인에 성공하는 그 찰나의 순간에, 회원가입과 가입부서 배치(테넌트 맵핑)를 백그라운드에서 동시에 끝내버린다"**는 뜻입니다.

1. **사용자 여부 확인**: SSO에서 날아온 토큰 속 이메일(예: `admin@company.com`)을 OurSaaS DB의 `users` 테이블에서 찾습니다.
2. **신규 유저일 경우 자동 가입 처리**:
   - 일치하는 데이터가 없다면 그 즉시 `INSERT INTO users ...` 를 실행하여 계정을 생성합니다.
   - 비밀번호는 난수(Rand)로 박아두거나 아예 비워둡니다 (앞으로 영원히 SSO로만 들어올 것이므로).
3. **테넌트 자동 입장 (도메인 맵핑 기법)**:
   - 가입한 직원의 이메일 도메인이 `@company.com` 입니다.
   - OurSaaS 관리자가 사전에 "이메일이 `@company.com` 이면 무조건 `[Company-Tenant-A]` 테넌트로 입장시켜라!" 라고 룰을 만들어 두었다면, 
   - 사용자를 `[Company-Tenant-A]`의 워크스페이스 공간과 바로 연결시켜 줍니다.

## 2. SAML 클레임 맵핑 (SAML Claims Mapping)
SSO 인증 서버는 "인증 성공" 이 외에도 부가적인 정보를 JSON 꾸러미(Claims)에 담아 줍니다.

```json
{
  "email": "lee@company.com",
  "name": "이대리",
  "department": "IT 개발실",
  "company_role": "System Administrator" // SSO 상의 직책 관리 데이터
}
```
OurSaaS 백엔드는 이 토큰의 `company_role` 필드를 까보고, "System Administrator"면 OurSaaS DB에서도 자동으로 Admin 그룹으로 세팅해주는 스크립트를 파싱 단계에 심어줍니다.

## 3. RBAC (역할 기반 접근 제어)의 적용 (API 라우터단)
이제 안전하게 사용자가 특정 테넌트(Workspace) 안에 들어왔고 롤(Role)을 부여받았습니다.
우리 파이썬 백엔드(Controller)는 이를 검사해 API 접근을 치단(통제)해야 합니다.

### 권한 모델 (예시)
- **Admin**: 멤버 초대, 모델 연동 결제키 셋업, 사내 시스템 프롬프트 일괄 수정, 타 부서 대화 내역 조회
- **Member**: 챗봇 사용, 자기 대화 기록 확인

### API 권한 데코레이터 방어구축 예시
```python
from functools import wraps
from flask import request, abort

def require_role(allowed_roles):
    """지정된 역할만 통과시키는 권한 인가 데코레이터"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # (프레임워크마다 다름) 현재 로그인한 멤버의 역할 조회
            current_role = get_current_user_role() 
            
            if current_role not in allowed_roles:
                abort(403, description="이 API를 호출할 권한(Admin)이 없습니다.")
            return f(*args, **kwargs)
        return decorated_function
    return decorator

class GlobalPromptSettingApi(Resource):
    # 어드민만 글로벌 프롬프트를 바꿀 수 있음!!!
    @require_role(['admin']) 
    def put(self):
        # 셋업 로직
        return {"msg": "사내 기본 지시사항 프롬프트가 변경되었습니다."}, 200
```

이와 같이 테넌트라는 **울타리(격리망)**를 세우고, SSO 코인으로 **입구를 통제(JIT/마운팅)**하며, 문 옆에 들어선 인원의 명찰을 보고 **들어갈 수 있는 방을 잠그는(RBAC)** 것이 B2B 엔터프라이즈 통합 아키텍처의 완전한 모습입니다.
