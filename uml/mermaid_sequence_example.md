# Mermaid Sequence Diagram Example

``` mermaid
sequenceDiagram
    participant User
    participant API
    participant Redis
    participant DB

    %% 반복 (loop)
    loop 문서 개수만큼 반복
        API->>API: 임베딩 생성
    end

    %% 조건 실행 (opt)
    opt 캐시 존재할 경우
        API->>Redis: 캐시 조회
        Redis-->>API: 캐시 데이터 반환
    end

    %% 분기 (alt)
    alt 저장 성공
        API->>DB: 데이터 저장
        DB-->>API: 성공 응답
    else 저장 실패
        API-->>User: 에러 반환
    end
```
