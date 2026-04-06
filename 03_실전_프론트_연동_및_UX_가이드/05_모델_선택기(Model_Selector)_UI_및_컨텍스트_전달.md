# 05. 모델 선택기(Model Selector) UI 및 컨텍스트 전달

사용자가 원하는 대화형 모델(Commercial LLM vs Local LLM)을 화면에서 직접 고를 수 있는 콤보박스와, 대화 세션을 어떻게 묶어서 백엔드에 보내야 하는지를 다룹니다.

## 1. 모델 리스트 조회 및 선택 UI (React 예시)
보통 백엔드에서 "현재 지원하는 모델 리스트 API"를 내려주면, 프론트에서 이를 Dropdown으로 그립니다.

```tsx
import React, { useState, useEffect } from 'react';

export default function ModelSelector() {
  const [models, setModels] = useState([]);
  const [selectedModel, setSelectedModel] = useState('gpt-3.5-turbo'); // 기본값

  // 1. 지원 모델 목록 조회
  useEffect(() => {
    fetch('/console/api/workspace/models')
      .then(res => res.json())
      .then(data => setModels(data.models)); // [{id: 'gpt-4', name: 'GPT-4'}, ...]
  }, []);

  return (
    <div className="flex items-center gap-2 mb-4">
      <span className="text-sm font-semibold">AI 모델 선택:</span>
      <select 
        value={selectedModel} 
        onChange={e => setSelectedModel(e.target.value)}
        className="border rounded p-1 text-sm bg-white cursor-pointer"
      >
        {models.map(m => (
          <option key={m.id} value={m.id}>{m.name}</option>
        ))}
      </select>
    </div>
  );
}
```

## 2. Conversation ID (대화 세션 유지 키값)

보통 채팅방(=`conversation_id`) 하나당 문맥이 하나로 유지되어야 합니다.
사용자가 첫 마디를 칠 때는 `conversation_id`를 보내지 않거나 null로 보내고, 
첫 번째 응답이 올 때 백엔드가 생성해준 `conversation_id`를 프론트 화면 상태에 저장해 둔 뒤, 두 번째 질문부터는 이 ID를 계속 실어서 보냅니다.

```tsx
const [conversationId, setConversationId] = useState<string | null>(null);

const handleSendMessage = async (query: string) => {
  const payload = {
    // 위에서 고른 모델 ID
    model_id: selectedModel, 
    query: query,
    // 첫 질문이면 null, 그 다음부터는 세션 ID를 물고 들어감
    conversation_id: conversationId 
  };

  const response = await fetch('/console/api/chat/send', {
    method: 'POST',
    body: JSON.stringify(payload)
  });
  
  const data = await response.json();
  
  // 첫 답변(또는 매번)에서 돌아온 ID를 세팅해주어야 문맥을 기억함!
  if (!conversationId && data.conversation_id) {
    setConversationId(data.conversation_id);
  }
};
```
이 구조가 세팅되면, 프론트엔드는 "현재 채팅방(conversation)의 일관성"을 유지하면서 백엔드의 스위칭 라우터에게 모델 통제를 안전하게 맡길 수 있게 됩니다.
