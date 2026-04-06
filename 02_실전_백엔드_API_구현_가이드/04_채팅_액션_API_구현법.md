# 04. 채팅 액션(피드백, 저장, 재생성) API 구현법

프론트엔드에서 AI의 답변에 대해 '좋아요/싫어요(피드백)', '폴더에 저장', '재생성' 등의 액션을 취할 때, 백엔드에서 이를 어떻게 받아 처리하는지 설계하는 방법론입니다.

이러한 API들은 대화 세션(`conversation_id`)과 구체적인 메시지 블록(`message_id`)을 정확히 타겟팅해야 합니다.

## 1. 피드백 (좋아요 / 싫어요) API
AI 모델의 품질을 평가(RLHF)하기 위해 필수적인 API입니다.

**라우터 예시**: `POST /console/api/messages/<message_id>/feedbacks`

```python
# controller.py
class MessageFeedbackApi(Resource):
    @login_required
    def post(self, message_id):
        parser = reqparse.RequestParser()
        # 'like' 또는 'dislike' 만 허용
        parser.add_argument('rating', type=str, required=True, choices=['like', 'dislike'])
        args = parser.parse_args()

        # 1. 메시지 존재 여부 및 소유권 확인
        message = MessageService.get_message(message_id, current_user.id)
        if not message:
            return {'error': '메시지를 찾을 수 없습니다.'}, 404

        # 2. 피드백 DB 저장 혹은 업데이트 (이미 좋아요를 눌렀는데 중복으로 누른 경우 등 처리)
        MessageService.create_or_update_feedback(
            message_id=message.id,
            user_id=current_user.id,
            rating=args['rating']
        )

        return {'status': 'success'}, 200
```

## 2. 특정 답변을 "프로젝트 폴더(지식베이스)"에 추가하는 API
단발성 채팅 응답을 영구적인 지식(Document/Knowledge)으로 승격시키는 엔드포인트입니다.

**라우터 예시**: `POST /console/api/workspace/folders/<folder_id>/documents`

```python
class SaveToFolderApi(Resource):
    @login_required
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('message_id', type=str, required=True)
        parser.add_argument('target_folder_id', type=str, required=True)
        args = parser.parse_args()

        # 1. 메시지 내용 긁어오기
        message = MessageService.get_message(args['message_id'], current_user.id)
        
        # 2. 지정된 폴더에 문서(Document) 엔티티로 변환하여 INSERT
        new_doc = DocumentService.create_document_from_text(
            folder_id=args['target_folder_id'],
            title=f"저장된 챗봇 답변 ({message.created_at})",
            content=message.answer_text
        )
        
        return {'status': 'saved', 'document_id': new_doc.id}, 201
```

## 3. 리프레쉬 (답변 재생성) 처리 로직
재생성은 별도의 전용 API를 두기보다는, **기존의 메인 채팅 API(`POST /chat/messages`)를 재활용**하되, 프론트에서 `regenerate: true` 같은 플래그를 넘겨주는 것이 유리합니다.

백엔드에서는 해당 파라미터가 들어올 경우:
1. 방금 달렸던 AI의 이전 `message` 레코드를 DB에서 찾아 `is_deleted = True` 처리하거나, 화면 노출에서 숨김.
2. 유저의 이전 질문(Prompt)을 다시 꺼내서 LLM 모델에 Input으로 밀어넣음.
3. 새로운 스트리밍(SSE) 응답 채널 오픈.

이 세 가지 "액션 API"가 튼튼하게 구현되어야 프론트엔드 UI 컴포넌트(ActionButtons)가 죽은 버튼이 되지 않고 정상 동작하게 됩니다. 실제 통합 파이썬 코드는 `05_단계별_실전_소스코드/step4_advanced_ui/action_api.py` 를 참고하세요.
