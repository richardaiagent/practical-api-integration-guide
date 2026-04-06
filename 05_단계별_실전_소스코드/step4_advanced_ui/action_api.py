from flask_restful import Resource, reqparse
import uuid

# 가짜 DB
fake_messages = {
    "msg_123": {"id": "msg_123", "content": "AI 답변 텍스트입니다.", "feedback": None}
}
fake_documents = {}

class MessageFeedbackApi(Resource):
    """[POST] 메세지 좋아요/싫어요 평가 API"""
    def post(self, message_id):
        parser = reqparse.RequestParser()
        parser.add_argument('rating', type=str, required=True, choices=['like', 'dislike'])
        args = parser.parse_args()

        msg = fake_messages.get(message_id)
        if not msg:
            return {'error': 'Message not found'}, 404
            
        # 상태 업데이트
        msg['feedback'] = args['rating']
        return {'status': 'success', 'current_rating': msg['feedback']}, 200

class SaveToProjectApi(Resource):
    """[POST] 챗봇의 특정 메세지를 프로젝트 워크스페이스(문서함)로 영구 저장"""
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('message_id', type=str, required=True)
        parser.add_argument('folder_id', type=str, required=True)
        args = parser.parse_args()

        msg = fake_messages.get(args['message_id'])
        if not msg:
            return {'error': 'Message not found'}, 404

        # 새로운 문서로 변환 (엔티티 변환)
        new_doc_id = str(uuid.uuid4())
        fake_documents[new_doc_id] = {
            "id": new_doc_id,
            "folder_id": args['folder_id'],
            "content": msg['content'],
            "title": "챗봇에서 스크랩한 답변"
        }
        
        return {'status': 'success', 'document_id': new_doc_id}, 201

class RegenerateMessageApi(Resource):
    """[POST] 같은 질문으로 다시 생성하기"""
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('original_user_msg_id', type=str, required=True)
        args = parser.parse_args()
        
        # 원본 유저 프롬프트(질문) DB에서 로드
        # 이전 AI 답변은 DB에서 안보이게(is_deleted) 처리
        # 새롭게 LLM 서버와 스트리밍 연동 로직 호출 (생략)
        
        return {
            'status': 'processing', 
            'new_message_id': str(uuid.uuid4()), 
            'message': '새로운 답변 생성을 시작합니다...'
        }, 200

# 라우터 등록 예시 스니펫
# api.add_resource(MessageFeedbackApi, '/messages/<string:message_id>/feedbacks')
# api.add_resource(SaveToProjectApi, '/workspace/documents/from-chat')
# api.add_resource(RegenerateMessageApi, '/chat/regenerate')
