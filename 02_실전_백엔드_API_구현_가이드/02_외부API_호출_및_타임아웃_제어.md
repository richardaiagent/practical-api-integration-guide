# 02. 외부 API 호출 및 타임아웃/재시도 제어

AI 모델 호출이나 결제망 호출 시 가장 무서운 적은 **"외부 서버가 무기한 응답하지 않는 것"**입니다. 이 상태로 우리 백엔드가 기다리면 전체 서비스가 다운됩니다.

## 1. Timeout 설정의 필수화

Python의 `requests` 라이브러리 사용 시, `timeout` 인자를 생략하면 영원히 기다립니다. 반드시 설정해야 합니다.

```python
import requests
import logging

def call_external_ai_service(payload):
    url = "https://external-ai-service.com/v1/generate"
    
    try:
        # connect timeout: 3초, read timeout: 15초
        response = requests.post(url, json=payload, timeout=(3, 15))
        response.raise_for_status() # HTTP 4XX, 5XX 에러 발생 시 Exception
        return response.json()
        
    except requests.exceptions.Timeout:
        logging.error("외부 AI 서비스 타임아웃 발생!")
        # 상태를 Timeout으로 변경하는 로직 호출 (TaskService.fail_task)
        raise TimeoutError("AI 서버가 응답하지 않습니다. 잠시 후 다시 시도해주세요.")
        
    except requests.exceptions.RequestException as e:
        logging.error(f"외부 API 통신 오류: {str(e)}")
        raise Exception("외부 연동 중 알 수 없는 오류가 발생했습니다.")
```

## 2. 재시도 로직 (Retry)

잠깐의 네트워크 순단으로 실패한 것을 방지하기 위해 1~2초 간격을 두고 3번까지 재시도하는 로직을 추가할 수 있습니다. `tenacity` 라이브러리를 사용하거나 직접 구현합니다.

**Tenacity 라이브러리 예시:**
```bash
pip install tenacity
```

```python
from tenacity import retry, wait_exponential, stop_after_attempt

# 2초, 4초, 8초.. 대기하며 최대 3번 시도
@retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(3))
def robust_external_call(payload):
    response = requests.post("https://api.example.com/data", json=payload, timeout=5)
    response.raise_for_status()
    return response.json()
```
이렇게 실패율이 높은 외부 시스템에는 파괴적인 장애를 막기 위해 타임아웃과 리트라이(Retry) 방어막을 쳐두어야 합니다.
