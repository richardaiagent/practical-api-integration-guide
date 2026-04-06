# 03. Postman 고급 자동화 테스트 시나리오

다단계 API(요청 ➔ 202 응답 ➔ 상태조회 ➔ 결과반환)를 Postman에서 수작업으로 일일이 GET, POST 누르며 테스트하는 것은 매우 비효율적입니다.

Postman의 **Tests 탭 (JavaScript)** 기능을 이용하면 이 다단계 흐름을 원클릭으로 자동화할 수 있습니다.

## 1. POST "작업 생성" 호출 후 Task ID 자동 저장

[POST `/tasks`] 요청 탭 ➔ **Tests**에 아래 스크립트 작성:

```javascript
// 응답 결과 파싱
var jsonData = pm.response.json();

if (pm.response.code === 202) {
    // 발급받은 task_id를 Postman 환경 변수에 자동 저장!
    pm.environment.set("current_task_id", jsonData.task_id);
    console.log("Task ID 저장됨: " + jsonData.task_id);
} else {
    pm.expect.fail("작업 생성 실패");
}
```

## 2. GET "상태 조회" (자동 Polling 처리법)

[GET `/tasks/{{current_task_id}}`] 요청 탭 ➔ **Tests**에 아래 스크립트 작성:

```javascript
var jsonData = pm.response.json();
var status = jsonData.status;

if (status === "pending" || status === "processing") {
    // 3초 기다렸다가 자기 자신(이 GET 요청)을 다시 실행하라! (재귀 호출)
    console.log("아직 처리 중... 3초 뒤 재시도합니다.");
    setTimeout(function() {
        postman.setNextRequest(pm.info.requestName);
    }, 3000);
} 
else if (status === "completed") {
    // 성공 시 폴링 루프 탈출
    console.log("작업 완료! 결과: " + jsonData.result);
    pm.test("Status is completed", function () {
        pm.expect(jsonData.status).to.eql("completed");
    });
    postman.setNextRequest(null);
} 
else {
    // 에러 발생 시
    pm.expect.fail("Task failed or cancelled: " + status);
    postman.setNextRequest(null);
}
```

## 3. 원클릭 실행 (Collection Runner)
이렇게 두 개의 Request를 만들어둔 뒤, Postman 좌측 `Collection` 폴더에서 **[Run collection]** 버튼을 누르면, Postman이 스스로 POST를 날려 ID를 따고, GET을 3초 간격으로 날리면서 'completed'가 뜰 때까지 자동 검증해 줍니다!
