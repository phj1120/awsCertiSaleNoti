#!/usr/bin/env python3
"""
AWS 자격증 할인 알림 서비스
- 퍼플렉시티 API와 Gemini AI를 활용한 할인 정보 자동 수집
- 이메일 알림 및 중복 방지 기능
- GitHub Actions를 통한 자동 실행
"""

import logging
import sys
import os
from datetime import datetime
from typing import List

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.config import config
from src.certification_parser import CertificationParser
from src.discount_detector import DiscountDetector
from src.history_manager import HistoryManager
from src.email_notifier import EmailNotifier

def setup_logging():
    """로깅 설정"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('logs/app.log', encoding='utf-8') if os.path.exists('logs') else logging.StreamHandler()
        ]
    )

def create_github_issue(title: str, body: str) -> bool:
    """GitHub Issues 생성"""
    try:
        import requests
        import os

        github_token = config.github_token
        if not github_token:
            logging.warning("GitHub token not found, skipping issue creation")
            return False

        # GitHub repository 정보 가져오기
        github_repository = os.getenv('GITHUB_REPOSITORY')
        if not github_repository:
            logging.warning("GITHUB_REPOSITORY not found, using default")
            github_repository = "your-username/awsCertiSaleNoti"

        # GitHub API로 이슈 생성
        url = f"https://api.github.com/repos/{github_repository}/issues"
        headers = {
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github.v3+json"
        }

        data = {
            "title": title,
            "body": body,
            "labels": ["bug", "auto-generated"]
        }

        response = requests.post(url, headers=headers, json=data, timeout=30)
        if response.status_code == 201:
            logging.info(f"GitHub issue created: {title}")
            return True
        else:
            logging.error(f"Failed to create GitHub issue: {response.status_code} - {response.text}")
            return False

    except Exception as e:
        logging.error(f"Error creating GitHub issue: {e}")
        return False

def main():
    """메인 실행 함수"""
    try:
        # 로깅 설정
        setup_logging()
        logger = logging.getLogger(__name__)

        logger.info("=== AWS 자격증 할인 알림 서비스 시작 ===")
        logger.info(f"실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # 1. 자격증 목록 파싱
        logger.info("자격증 목록을 파싱합니다...")
        parser = CertificationParser(config.certifications_file)
        certifications = parser.parse_certifications()
        logger.info(f"총 {len(certifications)}개 자격증을 로드했습니다.")

        # 2. 히스토리 관리자 초기화
        history_manager = HistoryManager(config.history_file)
        history = history_manager.load_history()

        # 3. 할인 정보 검색
        logger.info("할인 정보를 검색합니다...")
        detector = DiscountDetector()
        all_discounts = detector.detect_all_discounts(certifications)
        logger.info(f"총 {len(all_discounts)}개의 할인 정보를 발견했습니다.")

        # 4. 새로운 할인 정보 필터링 (중복 제거)
        new_discounts = []
        for discount in all_discounts:
            if not history_manager.is_duplicate_discount(discount, history):
                new_discounts.append(discount)
                history_manager.add_sent_discount(discount, history)

        logger.info(f"새로운 할인 정보: {len(new_discounts)}개")

        # 5. 할인 종료 예정 정보 확인
        expiring_discounts = history_manager.get_expiring_soon_discounts(history)
        logger.info(f"1주일 내 종료 예정 할인: {len(expiring_discounts)}개")

        # 6. 이메일 알림 발송
        notifier = EmailNotifier()

        # 새로운 할인 정보 알림
        if new_discounts:
            logger.info("새로운 할인 정보 이메일을 발송합니다...")
            if notifier.send_discount_notifications(new_discounts):
                logger.info("할인 정보 이메일 발송 완료")
            else:
                raise Exception("할인 정보 이메일 발송 실패")

        # 할인 종료 예정 알림
        if expiring_discounts:
            logger.info("할인 종료 예정 이메일을 발송합니다...")
            if notifier.send_expiring_notifications(expiring_discounts):
                logger.info("할인 종료 예정 이메일 발송 완료")
                # 종료 예정 알림 기록
                for discount_dict in expiring_discounts:
                    temp_discount = type('obj', (object,), discount_dict)()
                    temp_discount.certification_name = discount_dict['certification_name']
                    temp_discount.end_date = discount_dict['end_date']
                    history_manager.add_expiring_soon_alert(temp_discount, history)
            else:
                raise Exception("할인 종료 예정 이메일 발송 실패")

        # 7. 히스토리 업데이트 및 정리
        history['last_check'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        history_manager.cleanup_old_records(history)
        history_manager.save_history(history)

        # 8. 실행 결과 요약
        logger.info("=== 실행 완료 ===")
        logger.info(f"새로운 할인: {len(new_discounts)}개")
        logger.info(f"종료 예정 알림: {len(expiring_discounts)}개")
        logger.info(f"다음 실행: 내일 오전 7시")

        return True

    except Exception as e:
        logger.error(f"실행 중 오류 발생: {e}", exc_info=True)

        # GitHub Issues 생성
        error_title = f"자격증 할인 알림 서비스 오류 - {datetime.now().strftime('%Y-%m-%d')}"
        error_body = f"""
## 오류 정보

**발생 시간:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**오류 메시지:**
```
{str(e)}
```

**상세 로그:**
```
{logger.handlers[0].stream.getvalue() if hasattr(logger.handlers[0].stream, 'getvalue') else 'Log not available'}
```

이 이슈는 자동으로 생성되었습니다.
"""

        create_github_issue(error_title, error_body)
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)