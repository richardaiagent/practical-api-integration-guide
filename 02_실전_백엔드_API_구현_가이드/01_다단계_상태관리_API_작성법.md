# 01. 다단계 상태관리 API 작성법

이 가이드는 백엔드(Flask)에서 상태를 가진 모델(`TaskModel`)을 만들고, 상태 전이를 통제하는 컨트롤러(API)를 작성하는 요령을 담습니다. (실제 복사 가능한 소스코드는 `05_단계별_실전_소스코드/step1_state_machine` 폴더 참조)

## 원칙
1. API는 `(1) 작업 발급 API` 와 `(2) 작업 상태 조회 API` 두 개로 나눕니다.
2. 상태 변경은 오직 `Service` 레이어 안에서만 책임집니다.

## 가이드 흐름

### Step 1. 작업 발급용 API (`POST /tasks`)
클라이언트가 작업을 요청하면 즉시 응답만 줍니다.

```python
# controller.py
class AsyncTaskCreateApi(Resource):
    @login_required
    def post(self):
        # 1. 태스크 (Pending 상태) DB 인서트
        task = TaskService.create_pending_task(user_id=current_user.id)
        
        # 2. 비동기 백그라운드 워커 호출 (호출 후 바로 리턴)
        # celery.delay() 또는 background_thread.start()
        run_heavy_task_worker.delay(task.id)
        
        # 3. 클라이언트에 "접수 완료" (202 Accepted) 전송
        return {'task_id': task.id, 'status': 'pending'}, 202
```

### Step 2. 백그라운드 워커 로직
백그라운드에서 실제 Heavy 연산을 수행하면서 DB 상태를 업데이트합니다.

```python
# worker.py (Celery Task)
@celery.task
def run_heavy_task_worker(task_id):
    # 상태를 'PROCESSING'으로 변경
    TaskService.update_status(task_id, 'processing')
    
    try:
        # 무거운 작업 수행 (예시: 10초 대기 또는 AI 모델 호출)
        result = do_heavy_computation()
        
        # 성공 시 완료 처리
        TaskService.complete_task(task_id, result)
    except Exception as e:
        # 실패 시 에러 처리
        TaskService.fail_task(task_id, str(e))
```

### Step 3. 클라이언트 상태 조회 API (`GET /tasks/<task_id>`)
프론트엔드에서 주기적으로 호출하여 끝났는지 검사하는 엔드포인트입니다.

```python
# controller.py
class AsyncTaskStatusApi(Resource):
    @login_required
    def get(self, task_id):
        task = TaskService.get_task(task_id)
        if not task:
            return {'error': 'Not found'}, 404
            
        return {
            'task_id': task.id,
            'status': task.status, # 'pending', 'processing', 'completed', 'failed'
            'result': task.result # 완료 시 데이터
        }, 200
```
이 3박자가 모여 중급 이상의 "상태 기반 폴링 연동" 아키텍처가 완성됩니다.
