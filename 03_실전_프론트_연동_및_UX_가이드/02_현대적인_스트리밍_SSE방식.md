# 02. 현대적인 스트리밍 SSE(Server-Sent Events) 방식

폴링(Polling)은 여러 클라이언트가 1초마다 백엔드를 찌르면 서버 부하가 극심해집니다. 이를 해결하기 위해 HTTP 연결을 한 번만 수립하고 서버가 단방향으로 이벤트를 계속 푸시(Push)하는 **SSE(Server-Sent Events)** 방식을 씁니다. (ChatGPT가 한 글자씩 타이핑쳐주는 방식과 동일합니다)

## 1. 백엔드(Flask) SSE API 예시

백엔드는 `Response`를 수립해두고 `yield` 키워드를 사용해 데이터를 주기적으로 내뱉습니다.

```python
from flask import Response, stream_with_context
import time
import json

@app.route('/api/stream-task/<task_id>')
def stream_task_progress(task_id):
    def generate():
        # 작업이 끝날때까지 루프
        for progress in range(1, 101, 10):
            # 클라이언트에게 이벤트 포맷으로 데이터 푸시
            data = json.dumps({'task_id': task_id, 'progress': progress})
            yield f"data: {data}\n\n"
            time.sleep(1) # 실제로는 작업의 진척도에 따라 이벤트 발생
            
        # 완료 메시지
        yield f"data: {json.dumps({'status': 'completed'})}\n\n"

    # mimetype을 text/event-stream으로 주는 것이 핵심!
    return Response(stream_with_context(generate()), mimetype='text/event-stream')
```

## 2. 프론트엔드(Next.js) SSE 수신단 예시

프론트엔드는 일반 `fetch()`가 아닌 브라우저 내장 객체인 `EventSource`를 사용합니다.

```tsx
import React, { useState, useEffect } from 'react';

export default function SSESubscriber({ taskId }) {
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState('processing');

  useEffect(() => {
    // 1. 백엔드 스트리밍 엔드포인트에 연결
    const sse = new EventSource(`http://localhost:5001/api/stream-task/${taskId}`);

    // 2. 서버에서 데이터가 밀고 들어올 때마다 발생하는 이벤트 핸들러
    sse.onmessage = (event) => {
      const parsedData = JSON.parse(event.data);
      
      if (parsedData.progress) {
        setProgress(parsedData.progress);
      }
      
      if (parsedData.status === 'completed') {
        setStatus('completed');
        sse.close(); // 완료되면 끊어줍니다.
      }
    };

    // 3. 에러 처리 핸들러
    sse.onerror = (error) => {
      console.error("SSE 통신 에러:", error);
      setStatus('error');
      sse.close();
    };

    // 4. 컴포넌트 언마운트 시 강제 연결 해제
    return () => sse.close();
  }, [taskId]);

  return (
    <div className="p-4 bg-gray-50 rounded">
      <h3 className="font-bold">SSE 실시간 진행 상황</h3>
      {status === 'processing' ? (
        <p className="animate-pulse">서버에서 피드를 받고 있습니다... ({progress}%)</p>
      ) : (
        <p className="text-blue-500">스트리밍이 종료되었습니다. (최종완료)</p>
      )}
    </div>
  );
}
```

이 방식을 사용하면, 클라이언트는 서버에 요청 부하를 주지 않으면서도 **실시간성(Real-time UX)**을 극대화할 수 있습니다.
