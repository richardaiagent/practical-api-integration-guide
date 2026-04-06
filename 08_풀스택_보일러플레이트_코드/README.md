# 08. 풀스택 비동기 챗봇 보일러플레이트 (Lite)

이 폴더는 앞에서 배운 상태 머신, 멀티 LLM 라우팅, 보안 미들웨어 로직들을 하나로 묶어 직접 실행해 볼 수 있는 **초소형 풀스택(Full-Stack) 실행 환경**입니다.
복잡한 기존 솔루션 코드를 걷어내고, 오직 이 책에서 다룬 핵심 기능만 동작하도록 경량화(Lite) 하였습니다.

## 🚀 실행 가이드

### 1. 인프라 구축 (Docker)
PostgreSQL(DB)과 Redis(Cache/PubSub)를 로컬에 띄워야 합니다.

```bash
cd docker_env
# 백그라운드에서 DB와 Redis 컨테이너 시작
docker-compose up -d

# 실행 확인
docker ps
```
*팁: 처음 `up`을 실행할 때 `init.sql`이 자동으로 돌면서 테이블(DDL)과 기초 데이터(DML)를 셋업합니다.*

### 2. 백엔드 실행 (`uv` 패키지 매니저 활용)
요즘 파이썬 생태계에서 가장 빠르고 모던한 의존성 관리 도구인 **uv**를 사용합니다. `pip`나 가상환경 세팅이 필요 없습니다.

```bash
cd ../backend_flask

# 만약 uv가 설치되어 있지 않다면 먼저 설치하세요: (curl -LsSf https://astral.sh/uv/install.sh | sh 등)

# pyproject.toml 의존성을 읽어 초고속으로 동기화 및 실행 (자동 가상환경 구축)
uv run app.py
```
*(서버가 `http://localhost:5000` 에서 실행됩니다.)*

---

## 📂 폴더 구조 안내

- `docker_env/`: 로컬 인프라를 담당합니다.
- `backend_flask/`: 플라스크 기반의 로직 서버입니다. (uv, pyproject.toml 적용)
- `frontend_nextjs/`: (예정) React 18+ 와 TailwindCSS를 붙여 `ChatMessage.tsx`를 띄우는 화면 단위 폴더입니다.
