# 03. 트랜잭션과 보상 트랜잭션 (Saga 패턴)

여러 목적지(DB 테이블 또는 외부 서비스)에 연속적으로 데이터를 써야 할 때, **중간에 실패하면 앞서 성공했던 작업들까지 모두 처음 상태로 돌려놓는(Rollback) 것**이 트랜잭션의 기본(원자성)입니다. 

하지만, 외부 결제 서비스와 우리 DB를 함께 묶어 하나의 트랜잭션으로 처리하는 것은 불가능에 가깝습니다. 이때 **Saga 패턴**이 등장합니다.

## Saga 패턴 (보상 트랜잭션) 이란?
MSA나 분산 환경에서 각 서비스(API)별로 로컬 트랜잭션을 처리하되, 어딘가에서 에러가 발생하면 "앞서 성공했던 서비스들에게 취소(Undo) 요청을 순차적으로 보내는" 아키텍처 패턴입니다.

### 예시 흐름: [AI 아바타 동영상 생성 결제 승인]
1. 우리 DB에 `주문내역(Pending)` 생성 ➔ **[성공]**
2. 사용자 포인트 차감 (Point 테이블 Update) ➔ **[성공]**
3. 외부 GPU 렌더링 서버에 동영상 제작 요청 ➔ **[에러 발생!! (Timeout)]**

이대로 끝나버리면 유저는 포인트만 날리고 영상은 못 받는 엄청난 CS(고객 불만) 사태가 터집니다. 
따라서 에러를 잡은(Catch) 백엔드는 **보상(Compensation) 로직**을 가동합니다.

4. ❌ (보상 실행 1): 사용자 포인트 원상복구 (Point 테이블 +)
5. ❌ (보상 실행 2): 우리 DB 주문내역 `Failed` 처리

### 백엔드 (Python/Flask) 구현 핵심 포인트

```python
try:
    # 1. DB 주문 기록
    order = create_order()
    
    # 2. 포인트 차감 (이 안에서 자체 DB Commit 발생)
    deduct_point()
    
    # 3. 외부 API 호출
    response = call_external_gpu_server()
    if not response.ok:
        raise ExternalServerError("GPU 서버 응답 에러")
        
    # 모든 절차 완료
    complete_order(order)
    
except Exception as e:
    # --- 보상(Compensation) 시작 ---
    log.error(f"주문 실패, 보상 트랜잭션 실행: {str(e)}")
    rollback_deducted_point() # 포인트 롤백 함수
    mark_order_as_failed(order) # 주문 실패 처리
    raise e # 클라이언트에게 최종 에러 반환
```

이렇게 명시적으로 `except` 블록 또는 별도의 롤백 큐(Queue)를 두어, "앞선 작업의 역방향(Undo) 로직"을 반드시 작성해두는 것이 안정적인 API 서버의 핵심입니다.
