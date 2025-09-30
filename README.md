# AWS 자격증 할인 알림 서비스

회사 지원 자격증의 응시료 할인 정보를 자동으로 모니터링하고 이메일로 알려주는 서비스입니다.

## 🎯 주요 기능

- **자동 할인 검색**: 퍼플렉시티 API와 Gemini AI를 활용한 실시간 할인 정보 수집
- **중복 방지**: 이미 알림을 보낸 할인 정보는 재발송하지 않음
- **종료 예정 알림**: 할인 종료 1주일 전 미리 알림
- **이메일 알림**: HTML 형태의 상세한 할인 정보 이메일 발송
- **자동 실행**: GitHub Actions를 통한 매일 오전 7시 자동 실행
- **에러 모니터링**: 실패시 GitHub Issues 자동 생성

## 📋 지원 자격증

현재 다음 자격증들의 할인 정보를 모니터링합니다:

### AWS 자격증 (7개)
- AWS Certified Solutions Architect (Associate/Professional)
- AWS Certified SysOps Administrator Associate
- AWS Certified Developer Associate
- AWS Certified DevOps Engineer Professional
- AWS Certified Advanced Networking Specialty
- AWS Certified Database Specialty

### 기타 자격증 (7개)
- 정보처리기사
- 정보관리기술사 / 전자계산조작운용기술사
- OCP (Oracle Certified Professional)
- PMP (Project Management Professional)
- 국가공인 SQL 전문가(SQLP)
- Google Cloud Professional Data Engineer/ML Engineer

## 🚀 설치 및 설정

### 1. 저장소 클론
```bash
git clone https://github.com/your-username/awsCertiSaleNoti.git
cd awsCertiSaleNoti
```

### 2. 의존성 설치
```bash
pip install -r requirements.txt
```

### 3. 환경변수 설정

`.env.example`을 참고하여 `.env` 파일을 생성하고 다음 값들을 설정하세요:

```env
# API Keys
PERPLEXITY_API_KEY=your_perplexity_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Email Configuration
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
```

#### API 키 발급 방법:
- **Perplexity API**: [Perplexity Pro 구독](https://www.perplexity.ai/) 후 API 섹션에서 발급
- **Gemini API**: [Google AI Studio](https://aistudio.google.com/) 에서 무료 발급 가능

### 4. 설정 파일 수정

`config.json`에서 이메일 수신자를 설정하세요:

```json
{
  "email_recipients": [
    "your-actual-email@company.com"
  ],
  ...
}
```

### 5. 테스트 실행

```bash
# 기본 설정 테스트
python test_config.py

# 전체 기능 테스트 (API 키 필요)
python main.py
```

## ⚙️ GitHub Actions 설정

### 1. GitHub Secrets 설정

저장소 Settings > Secrets and variables > Actions에서 다음 시크릿들을 추가하세요:

- `PERPLEXITY_API_KEY`: 퍼플렉시티 API 키
- `GEMINI_API_KEY`: Gemini API 키
- `EMAIL_USER`: 발송용 이메일 주소
- `EMAIL_PASSWORD`: Gmail 앱 비밀번호

### 2. Gmail 앱 비밀번호 설정

1. Google 계정 > 보안 > 2단계 인증 활성화
2. 앱 비밀번호 생성
3. 생성된 16자리 비밀번호를 `EMAIL_PASSWORD`에 설정

### 3. 자동 실행 확인

- 매일 한국 시간 오전 7시에 자동 실행
- Actions 탭에서 실행 결과 확인 가능
- 수동 실행: Actions > "AWS 자격증 할인 알림" > "Run workflow"

## 📁 프로젝트 구조

```
awsCertiSaleNoti/
├── .github/
│   └── workflows/
│       └── check-discounts.yml    # GitHub Actions 워크플로우
├── src/
│   ├── __init__.py
│   ├── config.py                  # 설정 관리
│   ├── certification_parser.py    # CSV 파싱
│   ├── discount_detector.py       # AI 기반 할인 검색
│   ├── history_manager.py         # 중복 방지 및 히스토리 관리
│   └── email_notifier.py          # 이메일 발송
├── docs/
│   ├── requirements.md            # 프로젝트 요구사항
│   └── 자격증 목록.csv            # 모니터링 대상 자격증
├── data/                          # 히스토리 데이터 (자동 생성)
├── logs/                          # 로그 파일 (자동 생성)
├── config.json                    # 기본 설정
├── main.py                        # 메인 실행 파일
├── test_config.py                 # 설정 테스트
├── requirements.txt               # 의존성 패키지
└── README.md
```

## 🔍 사용법

### 로컬 실행
```bash
python main.py
```

### 특정 자격증만 테스트
```python
from src.certification_parser import CertificationParser
from src.discount_detector import DiscountDetector

# 자격증 로드
parser = CertificationParser("docs/자격증 목록.csv")
certifications = parser.parse_certifications()

# 특정 자격증 검색
aws_certs = [cert for cert in certifications if 'aws' in cert.name.lower()]
detector = DiscountDetector()
discounts = detector.detect_all_discounts(aws_certs)
```

## 🔧 커스터마이징

### 새로운 자격증 추가
`docs/자격증 목록.csv`에 새로운 행을 추가하세요.

### 검색 쿼리 수정
`config.json`의 `search_queries` 섹션에서 카테고리별 검색 쿼리를 수정할 수 있습니다.

### 이메일 템플릿 수정
`src/email_notifier.py`의 `create_discount_email()` 메서드를 수정하세요.

## 📊 모니터링

### 실행 로그 확인
- GitHub Actions: Actions 탭에서 실행 로그 확인
- 로컬: `logs/app.log` 파일 확인

### 히스토리 데이터
- `data/discount_history.json`: 발송된 알림 기록
- 중복 방지 및 종료 예정 알림에 사용

### 에러 처리
- 실행 실패시 자동으로 GitHub Issues 생성
- 이메일 발송 실패, API 호출 실패 등 상세 로그 기록

## 🚨 문제 해결

### 자주 발생하는 문제

1. **API 키 오류**
   - `.env` 파일이 올바르게 설정되었는지 확인
   - GitHub Secrets이 정확히 설정되었는지 확인

2. **이메일 발송 실패**
   - Gmail 앱 비밀번호가 올바른지 확인
   - 2단계 인증이 활성화되어 있는지 확인

3. **CSV 파싱 오류**
   - `docs/자격증 목록.csv` 파일의 인코딩이 UTF-8인지 확인
   - 필수 컬럼이 누락되지 않았는지 확인

4. **GitHub Actions 실행 실패**
   - Secrets 설정 확인
   - 워크플로우 권한 설정 확인

## 📝 라이센스

이 프로젝트는 MIT 라이센스 하에 제공됩니다.

## 🤝 기여하기

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 지원

문제가 발생하면 GitHub Issues를 통해 문의해주세요.