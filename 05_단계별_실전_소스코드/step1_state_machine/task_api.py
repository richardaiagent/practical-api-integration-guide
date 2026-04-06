from flask_restful import Resource, reqparse
import uuid

# 내부적으로 사용될 가짜 메모리 DB (실제로는 SQLAlchemy 연동)
fake_db = {}

class MockTaskCreateApi(Resource):
    """[POST] 1단계: 비동기 작업 발급 API"""
    def post(self):
        new_task_id = str(uuid.uuid4())
        
        # 1. 태스크 (Pending 상태) DB 인서트
        fake_db[new_task_id] = {
            "id": new_task_id,
            "status": "pending",
            "result": None
        }
        
        # 2. 클라이언트에 "접수 완료" (202 Accepted) 전송
        return {
            'task_id': new_task_id, 
            'status': 'pending',
            'message': '작업 접수 완료! 상태 조회 API로 확인하세요.'
        }, 202

class MockTaskStatusApi(Resource):
    """[GET] 2단계: 작업 상태 폴링용 API"""
    def get(self, task_id):
        task = fake_db.get(task_id)
        if not task:
            return {'error': 'Not found'}, 404
            
        return {
            'task_id': task['id'],
            'status': task['status'],
            'result': task['result']
        }, 200

class MockTaskCancelApi(Resource):
    """[POST] 3단계: 작업 취소 API"""
    def post(self, task_id):
        task = fake_db.get(task_id)
        if not task:
            return {'error': 'Not found'}, 404
            
        if task['status'] in ['completed', 'failed', 'cancelled']:
            return {'error': '이미 종료 혹은 취소된 작업입니다.'}, 400
            
        # 상태를 강제 변경
        fake_db[task_id]['status'] = 'cancelled'
        return {'message': '작업이 성공적으로 취소되었습니다.'}, 200
