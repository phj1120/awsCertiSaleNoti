# 🚀 AWS 자격증 할인 알림 서비스 설정 가이드

이 가이드는 처음 사용자를 위한 단계별 설정 방법을 제공합니다.

## 📋 준비사항 체크리스트

- [ ] GitHub 계정
- [ ] Gmail 계정 (이메일 발송용)
- [ ] Perplexity Pro 구독 (또는 다른 AI API)
- [ ] Google AI Studio 계정 (Gemini API)

## 🔧 1단계: 프로젝트 설정

### 1.1 저장소 포크 및 클론

```bash
# 1. GitHub에서 이 저장소를 Fork
# 2. 로컬에 클론
git clone https://github.com/YOUR_USERNAME/awsCertiSaleNoti.git
cd awsCertiSaleNoti

# 3. 의존성 설치
pip install -r requirements.txt
```

### 1.2 기본 테스트 실행

```bash
python test_config.py
```

모든 테스트가 통과하는지 확인하세요. (API 키 관련 오류는 정상)

## 🔑 2단계: API 키 발급

### 2.1 Google AI Studio (Gemini API)

1. [Google AI Studio](https://aistudio.google.com/) 접속
2. 로그인 후 "Get API key" 클릭
3. "Create API key" 선택
4. API 키 복사해두기

**무료 사용량**: 월 60회 호출 가능 (일일 1-2회 사용시 충분)

### 2.2 Perplexity API (선택사항)

1. [Perplexity](https://www.perplexity.ai/) Pro 구독
2. 설정 > API 키 발급
3. API 키 복사해두기

**참고**: Perplexity 대신 다른 검색 API나 웹 스크래핑으로 대체 가능

## 📧 3단계: Gmail 앱 비밀번호 설정

### 3.1 2단계 인증 활성화

1. [Google 계정 관리](https://myaccount.google.com/) 접속
2. 보안 > 2단계 인증 > 사용 설정

### 3.2 앱 비밀번호 생성

1. 보안 > 앱 비밀번호
2. "앱 선택" > 기타 (사용자 설정 이름)
3. "awsCertiNotifier" 입력
4. 생성된 16자리 비밀번호 복사

## ⚙️ 4단계: 환경변수 설정

### 4.1 로컬 개발용 (.env 파일)

프로젝트 루트에 `.env` 파일 생성:

```env
# API Keys
PERPLEXITY_API_KEY=pplx-your-api-key-here
GEMINI_API_KEY=your-gemini-api-key-here

# Email Configuration
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-16-digit-app-password
```

### 4.2 이메일 수신자 설정

`config.json` 파일에서 이메일 주소 수정:

```json
{
  "email_recipients": [
    "actual-recipient@company.com",
    "another-recipient@company.com"
  ],
  ...
}
```

## 🧪 5단계: 로컬 테스트

### 5.1 설정 테스트

```bash
python test_config.py
```

모든 테스트가 ✅ 통과하는지 확인

### 5.2 전체 기능 테스트

```bash
python main.py
```

**첫 실행시 예상 동작**:
- 자격증 목록 파싱 (14개)
- AI API 호출하여 할인 정보 검색
- 발견된 할인 정보가 있으면 이메일 발송
- 히스토리 파일 생성 (`data/discount_history.json`)

## 🤖 6단계: GitHub Actions 설정

### 6.1 GitHub Secrets 추가

저장소 > Settings > Secrets and variables > Actions:

| Secret Name | Value | 설명 |
|-------------|-------|------|
| `PERPLEXITY_API_KEY` | pplx-xxx... | 퍼플렉시티 API 키 |
| `GEMINI_API_KEY` | AIzaSy... | Gemini API 키 |
| `EMAIL_USER` | your@gmail.com | 발송용 이메일 |
| `EMAIL_PASSWORD` | 16자리 앱 비밀번호 | Gmail 앱 비밀번호 |

### 6.2 워크플로우 활성화

1. Actions 탭 > "I understand my workflows, go ahead and enable them"
2. "AWS 자격증 할인 알림" 워크플로우 확인
3. "Run workflow" 버튼으로 수동 테스트

### 6.3 스케줄 확인

- **자동 실행**: 매일 한국시간 오전 7시
- **cron 표현식**: `0 22 * * *` (UTC 22시 = KST 07시)

## 📊 7단계: 모니터링 설정

### 7.1 알림 확인

실행 후 다음을 확인하세요:

1. **이메일 수신**: 할인 정보가 발견되면 이메일 도착
2. **GitHub Actions 로그**: Actions 탭에서 실행 결과 확인
3. **히스토리 파일**: `data/discount_history.json` 생성됨

### 7.2 에러 모니터링

- 실행 실패시 자동으로 GitHub Issues 생성됨
- Issues 탭에서 "bug", "auto-generated" 라벨로 확인 가능

## 🔧 8단계: 커스터마이징 (선택사항)

### 8.1 자격증 목록 수정

`docs/자격증 목록.csv`에서 모니터링할 자격증 추가/제거:

```csv
"자격증명","지원금","응시비","난이도/준비기간","합격률","자격증 설명"
"새로운 자격증","50만원","20만원","중급, 2개월","70%","설명..."
```

### 8.2 검색 쿼리 튜닝

`config.json`의 `search_queries`에서 검색 키워드 최적화:

```json
{
  "search_queries": {
    "aws": "{cert_name} 할인 이벤트 프로모션 2025 50% 무료",
    "custom_category": "새로운 검색 패턴 {cert_name}"
  }
}
```

### 8.3 이메일 템플릿 수정

`src/email_notifier.py`에서 이메일 디자인 변경 가능

## ✅ 완료 체크리스트

설정 완료 후 다음을 확인하세요:

- [ ] 로컬 테스트 통과 (`python test_config.py`)
- [ ] 전체 기능 테스트 완료 (`python main.py`)
- [ ] GitHub Secrets 모두 설정
- [ ] GitHub Actions 수동 실행 성공
- [ ] 이메일 수신 확인
- [ ] 히스토리 파일 생성 확인 (`data/discount_history.json`)

## 🚨 문제 해결

### 자주 발생하는 문제들

| 문제 | 원인 | 해결방법 |
|------|------|----------|
| "No module named 'dotenv'" | 패키지 미설치 | `pip install -r requirements.txt` |
| "GEMINI_API_KEY not found" | 환경변수 미설정 | `.env` 파일 생성 및 API 키 설정 |
| 이메일 발송 실패 | 앱 비밀번호 오류 | Gmail 앱 비밀번호 재생성 |
| GitHub Actions 실패 | Secrets 미설정 | GitHub Secrets 확인 |
| CSV 파싱 오류 | 인코딩 문제 | 파일이 UTF-8로 저장되었는지 확인 |

### 로그 확인 방법

1. **로컬 실행**: 콘솔 출력 확인
2. **GitHub Actions**: Actions 탭 > 실행 기록 > 로그 다운로드
3. **상세 로그**: `logs/app.log` 파일 (로컬에서만)

## 📞 추가 도움

설정 중 문제가 발생하면:

1. GitHub Issues에 문의
2. 로그 파일 첨부
3. 실행 환경 정보 제공 (OS, Python 버전 등)

---

**설정 완료 시간**: 약 30-45분
**유지보수**: 월 1회 API 사용량 확인 권장