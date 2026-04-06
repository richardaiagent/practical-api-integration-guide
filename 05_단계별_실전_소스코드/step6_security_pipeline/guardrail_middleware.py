import re

class SecurityPipeline:
    """프론트엔드와 LLM 라우터 사이에 위치하는 양방향 가드레일/PII 미들웨어"""
    
    def __init__(self):
        # 1. 간단한 정규식 패턴 (전화번호, 이메일, 주민번호 등 확장 가능)
        self.pii_patterns = {
            "PHONE": r"01[016789]-?\d{3,4}-?\d{4}",
            "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        }
        
        # 2. RAI(금칙어/정책 위반) 리스트
        self.banned_words = ["해킹", "폭탄", "마약", "자살"]

    def _check_guardrail(self, text: str) -> bool:
        """입력/출력 문자열에 대해 유해성을 검사합니다."""
        for bad_word in self.banned_words:
            if bad_word in text:
                return False # 유해함
        return True # 안전함

    def process_input(self, original_prompt: str) -> tuple:
        """
        [1단계] LLM으로 보내기 전: RAI 검사 및 PII 마스킹 수행
        반환값: (안전한_프롬프트, 매핑_딕셔너리)
        """
        # 1. 입력 가드레일 검사
        if not self._check_guardrail(original_prompt):
            raise Exception("[가드레일 차단] 정책에 위배되는 단어가 포함되어 있습니다.")

        # 2. PII 마스킹 (치환)
        safe_prompt = original_prompt
        mapping_dict = {}
        counter = 1

        for ptype, pattern in self.pii_patterns.items():
            matches = re.finditer(pattern, safe_prompt)
            for match in matches:
                origin_val = match.group(0)
                mask_key = f"[{ptype}_{counter}]"
                
                mapping_dict[mask_key] = origin_val
                safe_prompt = safe_prompt.replace(origin_val, mask_key)
                counter += 1

        print(f"🔒 [Input 마스킹 완료] {original_prompt} ➔ {safe_prompt}")
        return safe_prompt, mapping_dict

    def process_output(self, llm_response: str, mapping_dict: dict) -> str:
        """
        [2단계] LLM에서 돌아온 후: 출력 확인 및 PII 원래대로 복원
        """
        # 1. 출력 가드레일 (할루시네이션이나 생성된 유해단어 체크)
        if not self._check_guardrail(llm_response):
            return "[시스템] 안전하지 않은 응답이 생성되어 차단되었습니다."
            
        # 2. PII 역치환 (복원)
        restored_response = llm_response
        for mask_key, origin_val in mapping_dict.items():
            restored_response = restored_response.replace(mask_key, origin_val)
            
        print(f"🔓 [Output 복원 완료] {llm_response} ➔ {restored_response}")
        return restored_response

# ==========================================
# 통합 테스트 (Controller/Service 단에서의 Usage 예제)
# ==========================================
if __name__ == "__main__":
    pipeline = SecurityPipeline()
    
    # 모의 유저 입력
    user_input = "안녕하세요! 내 이메일은 test@oursaas.com 이고, 전화번호는 010-1234-5678 야. 이메일 내용을 요약해줘."
    print("1. 원본 유저 입력:", user_input)
    
    try:
        # [Pipeline 1/2] 미들웨어가 입력값을 가로채서 안전하게 만듦
        safe_query, pii_mapping = pipeline.process_input(user_input)
        
        # ... (이 사이에서 이전 챕터의 LLMFactory 에 safe_query를 전달하여 LLM 통신 진행) ...
        # 모의 LLM 응답 (LLM은 마스킹된 키를 그대로 인지하고 답변함)
        mock_llm_answer = "네! 알겠습니다. 저장된 이메일 [EMAIL_1] 에 대한 정보를 [PHONE_1] 번호로 문자 요약본 발송해 드리겠습니다."
        
        # [Pipeline 2/2] 미들웨어가 LLM 응답을 받아 다시 복원함
        final_answer = pipeline.process_output(mock_llm_answer, pii_mapping)
        
        print("\n최종 프론트엔드로 전달할 응답:", final_answer)
        
    except Exception as e:
        print("에러:", str(e))
