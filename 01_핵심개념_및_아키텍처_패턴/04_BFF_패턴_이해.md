# 04. BFF (Backend For Frontend) 패턴

백엔드는 여러 마이크로서비스 또는 모듈(Auth, User, GPT 통신, 결제)로 나뉘어 있을 수 있습니다. 프론트엔드가 이 4군데의 API를 화면 하나를 띄우기 위해 개별적으로 호출한다면 어떨까요?

- 로딩 지연 (네트워크 병목)
- 프론트엔드 코드의 기형적 비대화
- 모바일 환경에서의 취약함

이 문제를 해결하는 것이 **BFF (Backend for Frontend)** / 또는 파사드(Facade) 계층입니다.

```mermaid
graph TD
    Client["📱 Client (Web/Mobile/App)"]
    
    subgraph "AIonu Backend (BFF Layer)"
        BFF["⚙️ BFF Controller <br/> (Dashboard API)"]
    end
    
    subgraph "Internal Modules & Services"
        Auth["🔐 Auth Module"]
        DB[("🗄️ Database (Apps, Notes)")]
        LLM["🤖 OpenAI / LLM Service"]
        Storage["☁️ File Storage"]
    end

    Client -- "1. 단일 API 호출 (GET /dashboard)" --> BFF
    
    BFF -- "2. 비동기 병렬 데이터 수집" --> Auth
    BFF -- "3. 메모 및 앱 정보 조회" --> DB
    BFF -- "4. 외부 LLM 프록시 통신" --> LLM
    BFF -- "5. 파일 정보 확인" --> Storage
    
    BFF -- "6. 통합된 JSON 데이터 반환" --> Client
```

## BFF 패턴의 핵심 역할

1. **데이터 집계(Aggregating)**:
   - 프론트엔드는 `/api/bff/dashboard` 하나만 호출합니다.
   - BFF(우리 Flask 백엔드의 특정 컨트롤러)가 내부적으로 User 정보 DB 조회, 포인트 정보 DB 조회, 최고 인기 모델 랭킹 API 조회를 동시에(비동기 병렬) 처리합니다.
   - 그 결과를 예쁜 1개의 JSON 덩어리로 합쳐서 프론트엔드에 내려줍니다.

2. **포맷 변환(Formatting)**:
   - DB에 저장된 날짜 포맷이 YYYYMMDD인데 프론트엔드는 "YYYY년 MM월 DD일"이 필요하다면, 프론트에서 변환하지 않고 BFF가 포맷팅해서 줍니다.

3. **보안(Security)**:
   - 프론트엔드가 직접 외부 OpenAI 서버를 찌르면 API Key가 유출됩니다.
   - 클라이언트 ➔ 우리 BFF 서버 ➔ OpenAI 서버 구조로 숨은 프록시(Proxy) 역할을 합니다.

## 요약
다단계 및 고도화 API 연동 시, 프론트엔드쪽 로직이 너무 복잡해진다면 **"혹시 백엔드에서 조합해서 내려주는 통합 전용 API(BFF)를 하나 파주는게 낫지 않을까?"**라고 고민해 보는 것이 좋습니다.
