# 03. 작업 정지 및 취소(Cancel) API 만들기

사용자가 "보고서 생성" 버튼을 눌렀는데 도중에 마음이 바뀌어 "취소" 버튼을 누른 경우, 백그라운드 워커를 어떻게 멈출 수 있을까요?

## 1. 취소 API 로직 (`POST /tasks/<task_id>/cancel`)

가장 쉬운 방법은 DB의 `status`를 `CANCELLED`로 덮어쓰는 것입니다.

```python
# controller.py
class AsyncTaskCancelApi(Resource):
    @login_required
    def post(self, task_id):
        # 1. 태스크 검증
        task = TaskService.get_task(task_id)
        if not task or task.status in ['completed', 'failed']:
            return {'error': '이미 종료된 작업입니다.'}, 400
            
        # 2. DB 상태 업데이트
        TaskService.update_status(task_id, 'cancelled')
        
        # (옵션) Celery 사용 시 강제 종료 명령 던지기 (강력한 방법)
        # celery_app.control.revoke(task.celery_job_id, terminate=True)
        
        return {'message': '작업이 취소되었습니다.'}, 200
```

## 2. 백그라운드 워커 측의 능동적 대응

위에서 DB를 `CANCELLED`로 바꿨다고 워커가 알아서 멈추진 않습니다(Celery 강제 종료를 쓰지 않는 이상). 워커 로직에서 루프나 단계마다 DB를 확인해 스스로 종료해야 안전합니다.

```python
# worker.py
def process_long_document(task_id, document_pages):
    for i, page in enumerate(document_pages):
        # 매 페이지 처리 직전 상태 검사!
        current_status = TaskService.get_status(task_id)
        
        if current_status == 'cancelled':
            logging.info(f"Task {task_id} received cancel signal. Stopping at page {i}.")
            break # 반복문(작업) 즉시 중지!
            
        # 정상 처리 로직
        analyze_page(page)
        
        # 진행률 업데이트 (예: 50%)
        progress = int((i / len(document_pages)) * 100)
        TaskService.update_progress(task_id, progress)

    # 파이널 마무리
    if current_status != 'cancelled':
        TaskService.complete_task(task_id)
```

이 패턴이 바로 대규모 언어 모델(LLM)이나 장시간 배치 작업을 다룰 때 필수적으로 적용되는 "State-checking 캔슬 방식" 입니다.
