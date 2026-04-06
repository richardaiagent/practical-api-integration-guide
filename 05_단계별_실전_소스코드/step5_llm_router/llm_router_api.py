from flask_restful import Resource, reqparse
import uuid

# ==========================================
# 1. 팩토리 (LLM Provider Abstraction)
# ==========================================
class BaseLLMProvider:
    def generate(self, prompt: str, history: list):
        raise NotImplementedError

class OpenAIProvider(BaseLLMProvider):
    def generate(self, prompt, history):
        # requests.post("https://api.openai.com/v1/chat/completions", headers=...)
        return f"[OpenAI GPT] 응답 완료! (과거기억 {len(history)}건 참조)"

class InternalLocalProvider(BaseLLMProvider):
    def generate(self, prompt, history):
        # 내부 망 GPU 서버 호출 (보안상 외부 차단)
        # requests.post("http://192.168.1.10:8000/generate", ...)
        return f"[내부 vLLM 로컬 모델] 사내 데이터 보안을 유지하며 응답합니다."

# 팩토리 클래스
class LLMFactory:
    @staticmethod
    def get_provider(model_id: str) -> BaseLLMProvider:
        if "gpt" in model_id.lower():
            return OpenAIProvider()
        elif "local" in model_id.lower():
            return InternalLocalProvider()
        else:
            raise ValueError(f"지원하지 않거나 권한이 없는 모델입니다: {model_id}")

# ==========================================
# 2. 통합 라우터(Controller) API
# ==========================================
# 가상 DB 모의용 저장소
fake_chat_db = {}

class ChatRouterApi(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('model_id', type=str, required=True, help="어떤 모델을 사용할지 필수 입력")
        parser.add_argument('query', type=str, required=True)
        parser.add_argument('conversation_id', type=str, required=False) # 처음엔 null
        args = parser.parse_args()
        
        # 1. 컨텍스트 및 히스토리 관리
        conv_id = args.get('conversation_id')
        if not conv_id:
            conv_id = f"conv_{uuid.uuid4().hex[:8]}"
            fake_chat_db[conv_id] = [] # 새 채팅 시작
            
        history = fake_chat_db[conv_id]
        
        # 2. 슬라이딩 윈도우 (최근 5개 대화만 유지하여 비용 및 한계 방어)
        MAX_HISTORY = 5
        recent_history = history[-MAX_HISTORY:] if len(history) > MAX_HISTORY else history
        
        # 3. 팩토리로 모델 구현체 꺼내기 (핵심 라우팅 로직)
        try:
            llm_engine = LLMFactory.get_provider(args['model_id'])
        except ValueError as e:
            return {'error': str(e)}, 400
            
        # 4. 외부/내부 LLM 호출 (동기식 예제)
        reply = llm_engine.generate(prompt=args['query'], history=recent_history)
        
        # 5. DB에 유저 질문과 AI 답변 이력 누적 (상태 저장)
        history.append({"role": "user", "content": args['query']})
        history.append({"role": "assistant", "content": reply})
        
        return {
            'status': 'success',
            'conversation_id': conv_id,
            'model_used': args['model_id'],
            'answer': reply
        }, 200
