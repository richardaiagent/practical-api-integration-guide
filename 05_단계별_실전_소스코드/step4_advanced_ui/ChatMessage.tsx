import React, { useState } from 'react';
// 아이콘 라이브러리 (Lucide-react, Heroicons 등 사용 가정)
import { Copy, ThumbsUp, ThumbsDown, RefreshCw, FolderPlus, Globe } from 'lucide-react';

interface ChatMessageProps {
  messageId: string;
  content: string;
  isStreaming: boolean; // 아직 AI가 타이핑 중인지 (완료 전)
}

export default function ChatMessageBlock({ messageId, content, isStreaming }: ChatMessageProps) {
  const [feedback, setFeedback] = useState<'none' | 'like' | 'dislike'>('none');

  // 1. 클립보드 복사 로직
  const handleCopy = () => {
    navigator.clipboard.writeText(content);
    alert('복사되었습니다!');
  };

  // 2. 피드백 API 호출 로직
  const handleFeedback = async (type: 'like' | 'dislike') => {
    setFeedback(type);
    try {
      // POST /console/api/messages/{messageId}/feedbacks
      console.log(`Sending feedback: ${type} for msg: ${messageId}`);
      // await axios.post(`/api/messages/${messageId}/feedback`, { rating: type });
    } catch (err) {
      console.error(err);
    }
  };

  // 3. 리프레쉬 로직 (다시 생성 API 찌르기)
  const handleRegenerate = () => {
    if(confirm("이전 답변은 사라집니다. 다시 생성하시겠습니까?")) {
      console.log('Triggering regenerate API...');
    }
  };

  // 4. 폴더/워크스페이스 추가 API 찌르기
  const handleSaveToProject = () => {
    console.log('Saving content to workspace database...');
  };

  return (
    <div className="flex flex-col mb-4 p-4 border rounded shadow-sm bg-white">
      {/* 텍스트 내용 */}
      <div className="prose mb-3 min-h-[50px]">
        {content}
        {isStreaming && <span className="animate-pulse">...</span>}
      </div>

      {/* 완료된 후에만 노출되는 강력한 UI 액션 툴바 */}
      {!isStreaming && (
        <div className="flex items-center gap-3 mt-2 text-gray-500 border-t pt-2">
          
          <button onClick={handleCopy} className="hover:text-black flex items-center gap-1 text-sm">
            <Copy size={16} /> 복사
          </button>
          
          <div className="flex bg-gray-100 rounded p-1 gap-1">
            <button 
                onClick={() => handleFeedback('like')} 
                className={`p-1 rounded ${feedback === 'like' ? 'bg-blue-100 text-blue-600' : 'hover:bg-gray-200'}`}
            >
              <ThumbsUp size={16} />
            </button>
            <button 
                onClick={() => handleFeedback('dislike')} 
                className={`p-1 rounded ${feedback === 'dislike' ? 'bg-red-100 text-red-600' : 'hover:bg-gray-200'}`}
            >
              <ThumbsDown size={16} />
            </button>
          </div>

          <button onClick={handleRegenerate} className="hover:text-black flex items-center gap-1 text-sm">
            <RefreshCw size={16} /> 새 답변
          </button>

          <button onClick={handleSaveToProject} className="hover:text-black flex items-center gap-1 text-sm">
            <FolderPlus size={16} /> 폴더에 추가
          </button>

          <button className="hover:text-black flex items-center gap-1 text-sm ml-auto text-blue-600">
            <Globe size={16} /> 웹 검색 연계
          </button>

        </div>
      )}
    </div>
  );
}
