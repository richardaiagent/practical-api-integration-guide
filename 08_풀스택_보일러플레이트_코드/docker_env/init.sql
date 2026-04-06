-- ============================================
-- 08. 풀스택 보일러플레이트 초기화 스크립트 (DDL/DML)
-- ============================================

-- 1. 테넌트(워크스페이스) 테이블
CREATE TABLE IF NOT EXISTS tenants (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    domain VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. 사용자 테이블 (JIT 프로비저닝 대상)
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    tenant_id INT NOT NULL REFERENCES tenants(id),
    email VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(50) DEFAULT 'member', -- 'admin', 'member'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. 상태 머신 (비동기 Task) 제어 테이블
CREATE TABLE IF NOT EXISTS api_tasks (
    task_id VARCHAR(100) PRIMARY KEY,
    user_id INT REFERENCES users(id),
    status VARCHAR(20) NOT NULL, -- PENDING, PROCESSING, COMPLETED, FAILED
    result_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. 시스템 설정 테이블 (어드민 콘솔 제어용 - 09장)
CREATE TABLE IF NOT EXISTS system_configs (
    config_key VARCHAR(50) PRIMARY KEY,
    config_value VARCHAR(255) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 기초 테스트 데이터 삽입 (DML)
-- ============================================
INSERT INTO tenants (name, domain) VALUES ('데모 컴퍼니', 'demo.com') ON CONFLICT DO NOTHING;
-- 최초 테스트용 어드민 관리자 하나 생성해둠
INSERT INTO users (tenant_id, email, role) VALUES (1, 'admin@demo.com', 'admin') ON CONFLICT DO NOTHING;

-- 시스템 기본 설정 등록 (어드민이 화면에서 바꿀 수 있는 설정들)
INSERT INTO system_configs (config_key, config_value) VALUES ('DEFAULT_LLM', 'gpt-4o') ON CONFLICT DO NOTHING;
INSERT INTO system_configs (config_key, config_value) VALUES ('USE_WEB_SEARCH', 'false') ON CONFLICT DO NOTHING;
