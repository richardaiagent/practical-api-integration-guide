# 05. 멀티 LLM 라우팅 및 대화 메모리(Context) 구조

사용자는 상황에 따라 OpenAI의 GPT, Google의 Gemini, 또는 회사 내부망에 구축된 Local LLM(vLLM, Ollama 등)을 선택해 질문하고 싶어 합니다. 이를 유연하게 지원하려면 백엔드 아키텍처에서 **"Model Router(어댑터 패턴)"**와 **"대화 히스토리 슬라이딩 윈도우"**를 설계해야 합니다.

## 1. 어댑터(Adapter) / 팩토리(Factory) 패턴의 도입

프론트엔드가 각 LLM의 API 규격(OpenAI 형식, Gemini 형식)에 맞춰 매번 다르게 요청을 조립한다면 코드가 걷잡을 수 없이 지저분해집니다.
**백엔드는 단일화된 공통 API 구조**를 열어주고, 그 뒤에서 분기(Switch) 시켜줘야 합니다.

### 공통 API 규격 설계 (프론트 ➔ 백엔드)
```json
// POST /console/api/chat/send
{
  "model_id": "gpt-4-turbo", // 사용자가 셀렉터에서 고른 모델
  "query": "안녕하세요!",
  "conversation_id": "conv-xyz-123"
}
```

### 팩토리 패턴(Factory Pattern) 예시
백엔드는 들어온 `model_id`를 검사하여 알맞은 드라이버(클래스)를 꺼냅니다.
```python
class LLMProviderFactory:
    @staticmethod
    def get_provider(model_id: str):
        if model_id.startswith("gpt"):
            return OpenAILLMProvider()
        elif model_id.startswith("gemini"):
            return GeminiLLMProvider()
        elif model_id == "local-llama3":
            return LocalVLLMProvider()
        else:
            raise ValueError("지원하지 않는 모델입니다.")
```

## 2. 컨텍스트 윈도우(Context Window) 리미트와 요약

LLM에게 "안녕" 한마디를 보낼지라도, 이전의 대화 내역 전체를 같이 보내야(Context) 문맥을 이해합니다.
하지만 무한정 보낼 수 없으므로(비용 발생 및 토큰 제한 초과), 백엔드에서는 **슬라이딩 윈도우(Sliding Window)** 기법을 사용합니다.

```python
# 가장 최근 대화 N개만 골라서 넘기기
MAX_HISTORY = 10 
# DB에서 해당 conversation_id의 대화내역을 시간순으로 가져옴
history = MessageService.get_messages(conversation_id) 

# 뒤에서부터 N개만 자름 (가장 오래된 것은 버려짐)
recent_context = history[-MAX_HISTORY:] 

# 최종 LLM 서버로 날릴 페이로드 조립
messages_payload = [
    {"role": "system", "content": "너는 OurSaaS의 유능한 프로그래밍 비서야."},
    # 이전 대화 10개 병합
    *[{"role": msg.role, "content": msg.content} for msg in recent_context],
    # 사용자가 방금 친 최신 질문
    {"role": "user", "content": query}
]
```
이렇게 **'가장 최근 N개의 기억력'만 유지**해 주는 것이 속도와 비용을 다 잡는 실무적인 프롬프팅 최적화 방식입니다.
