#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
설정 및 기본 기능 테스트 스크립트
실제 API 호출 없이 기본 구조와 설정을 테스트합니다.
"""

import sys
import os
import logging
from datetime import datetime

# Windows 한글 출력 문제 해결
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """모든 모듈이 정상적으로 import되는지 테스트"""
    print("[IMPORT] 모듈 import 테스트...")
    try:
        from src.config import config
        from src.certification_parser import CertificationParser, Certification
        from src.discount_detector import DiscountDetector, DiscountInfo
        from src.history_manager import HistoryManager
        from src.email_notifier import EmailNotifier
        print("✅ 모든 모듈 import 성공")
        return True
    except Exception as e:
        print(f"❌ 모듈 import 실패: {e}")
        return False

def test_config():
    """설정 로드 테스트"""
    print("\n⚙️ 설정 로드 테스트...")
    try:
        from src.config import config

        # 기본 설정 확인 (환경변수는 제외)
        print(f"  - 이메일 수신자: {config.email_recipients}")
        print(f"  - SMTP 서버: {config.smtp_server}:{config.smtp_port}")
        print(f"  - 자격증 파일: {config.certifications_file}")
        print(f"  - 히스토리 파일: {config.history_file}")
        print(f"  - 검색 쿼리 수: {len(config.search_queries)}")

        # 환경변수 확인 (값은 표시하지 않음)
        env_vars = ['PERPLEXITY_API_KEY', 'GEMINI_API_KEY', 'EMAIL_USER', 'EMAIL_PASSWORD']
        missing_vars = []

        for var in env_vars:
            try:
                value = getattr(config, var.lower())
                if value:
                    print(f"  - {var}: ✅ 설정됨")
                else:
                    missing_vars.append(var)
                    print(f"  - {var}: ❌ 미설정")
            except ValueError:
                missing_vars.append(var)
                print(f"  - {var}: ❌ 미설정")

        if missing_vars:
            print(f"\n⚠️ 미설정 환경변수: {', '.join(missing_vars)}")
            print("💡 .env 파일을 생성하고 필요한 값들을 설정해주세요.")

        print("✅ 설정 로드 완료")
        return True

    except Exception as e:
        print(f"❌ 설정 로드 실패: {e}")
        return False

def test_csv_parsing():
    """CSV 파싱 테스트"""
    print("\n📋 CSV 파싱 테스트...")
    try:
        from src.certification_parser import CertificationParser

        parser = CertificationParser("docs/자격증 목록.csv")
        certifications = parser.parse_certifications()

        print(f"  - 파싱된 자격증 수: {len(certifications)}")

        if certifications:
            # 첫 번째 자격증 정보 출력
            first_cert = certifications[0]
            print(f"  - 첫 번째 자격증: {first_cert.name}")
            print(f"  - 지원금: {first_cert.support_amount}")
            print(f"  - 검색 카테고리: {first_cert.get_search_category()}")

            # 각 카테고리별 자격증 수 확인
            categories = {}
            for cert in certifications:
                category = cert.get_search_category()
                categories[category] = categories.get(category, 0) + 1

            print("  - 카테고리별 분포:")
            for category, count in categories.items():
                print(f"    * {category}: {count}개")

        print("✅ CSV 파싱 성공")
        return True

    except Exception as e:
        print(f"❌ CSV 파싱 실패: {e}")
        return False

def test_history_manager():
    """히스토리 관리자 테스트"""
    print("\n💾 히스토리 관리자 테스트...")
    try:
        from src.history_manager import HistoryManager
        from src.discount_detector import DiscountInfo

        # 테스트용 히스토리 파일
        test_history_file = "data/test_history.json"

        manager = HistoryManager(test_history_file)

        # 빈 히스토리 로드
        history = manager.load_history()
        print(f"  - 초기 히스토리 구조: {list(history.keys())}")

        # 테스트용 할인 정보 생성
        test_discount = DiscountInfo(
            certification_name="테스트 자격증",
            discount_type="percentage",
            discount_value="20%",
            original_price="100,000원",
            discounted_price="80,000원",
            start_date="2025-01-01",
            end_date="2025-01-31",
            source_url="https://test.com",
            description="테스트 할인",
            found_date=datetime.now().strftime('%Y-%m-%d')
        )

        # 중복 확인 테스트
        is_duplicate_before = manager.is_duplicate_discount(test_discount, history)
        print(f"  - 중복 확인 (추가 전): {is_duplicate_before}")

        # 할인 정보 추가
        manager.add_sent_discount(test_discount, history)
        manager.save_history(history)

        # 중복 확인 재테스트
        is_duplicate_after = manager.is_duplicate_discount(test_discount, history)
        print(f"  - 중복 확인 (추가 후): {is_duplicate_after}")

        # 만료 예정 할인 확인
        expiring = manager.get_expiring_soon_discounts(history)
        print(f"  - 만료 예정 할인 수: {len(expiring)}")

        # 테스트 파일 정리
        if os.path.exists(test_history_file):
            os.remove(test_history_file)

        print("✅ 히스토리 관리자 테스트 성공")
        return True

    except Exception as e:
        print(f"❌ 히스토리 관리자 테스트 실패: {e}")
        return False

def test_email_structure():
    """이메일 구조 테스트 (실제 발송 제외)"""
    print("\n📧 이메일 구조 테스트...")
    try:
        from src.email_notifier import EmailNotifier
        from src.discount_detector import DiscountInfo

        notifier = EmailNotifier()

        # 테스트용 할인 정보
        test_discounts = [
            DiscountInfo(
                certification_name="AWS Solutions Architect Associate",
                discount_type="percentage",
                discount_value="30%",
                original_price="150달러",
                discounted_price="105달러",
                start_date="2025-01-01",
                end_date="2025-01-31",
                source_url="https://aws.amazon.com",
                description="신년 특별 할인",
                found_date=datetime.now().strftime('%Y-%m-%d')
            )
        ]

        # 이메일 내용 생성 테스트
        html_content = notifier.create_discount_email(test_discounts)
        print(f"  - 할인 이메일 HTML 길이: {len(html_content)} 문자")
        print(f"  - HTML 태그 포함 여부: {'<html>' in html_content}")

        # 만료 예정 이메일 테스트
        expiring_data = [test_discounts[0].to_dict()]
        expiring_html = notifier.create_expiring_email(expiring_data)
        print(f"  - 만료 예정 이메일 HTML 길이: {len(expiring_html)} 문자")

        print("✅ 이메일 구조 테스트 성공")
        return True

    except Exception as e:
        print(f"❌ 이메일 구조 테스트 실패: {e}")
        return False

def main():
    """모든 테스트 실행"""
    print("🧪 AWS 자격증 할인 알림 서비스 - 설정 테스트")
    print("=" * 50)

    tests = [
        test_imports,
        test_config,
        test_csv_parsing,
        test_history_manager,
        test_email_structure
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ 테스트 실행 중 오류: {e}")

    print("\n" + "=" * 50)
    print(f"🎯 테스트 결과: {passed}/{total} 통과")

    if passed == total:
        print("🎉 모든 기본 테스트 통과!")
        print("\n📝 다음 단계:")
        print("1. .env 파일 생성 및 API 키 설정")
        print("2. config.json에서 이메일 주소 설정")
        print("3. python main.py 실행하여 전체 기능 테스트")
    else:
        print("⚠️ 일부 테스트 실패. 위 오류를 확인해주세요.")

    return passed == total

if __name__ == "__main__":
    main()