import json
import os
from typing import List, Dict, Set
from datetime import datetime, timedelta
import logging
from src.discount_detector import DiscountInfo

class HistoryManager:
    def __init__(self, history_file: str):
        self.history_file = history_file
        self.logger = logging.getLogger(__name__)

        # 데이터 디렉토리 생성
        os.makedirs(os.path.dirname(history_file), exist_ok=True)

    def load_history(self) -> Dict:
        """히스토리 파일 로드"""
        if not os.path.exists(self.history_file):
            return {
                'sent_discounts': [],
                'expiring_soon_alerts': [],
                'last_check': None
            }

        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Error loading history: {e}")
            return {
                'sent_discounts': [],
                'expiring_soon_alerts': [],
                'last_check': None
            }

    def save_history(self, history: Dict):
        """히스토리 파일 저장"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving history: {e}")

    def is_duplicate_discount(self, discount: DiscountInfo, history: Dict) -> bool:
        """중복 할인 알림인지 확인"""
        sent_discounts = history.get('sent_discounts', [])

        for sent in sent_discounts:
            if (sent.get('certification_name') == discount.certification_name and
                sent.get('discount_value') == discount.discount_value and
                sent.get('start_date') == discount.start_date and
                sent.get('end_date') == discount.end_date):
                return True

        return False

    def is_expiring_soon_already_sent(self, discount: DiscountInfo, history: Dict) -> bool:
        """할인 종료 예정 알림을 이미 보냈는지 확인"""
        expiring_alerts = history.get('expiring_soon_alerts', [])

        for alert in expiring_alerts:
            if (alert.get('certification_name') == discount.certification_name and
                alert.get('end_date') == discount.end_date):
                return True

        return False

    def add_sent_discount(self, discount: DiscountInfo, history: Dict):
        """발송한 할인 정보 기록"""
        if 'sent_discounts' not in history:
            history['sent_discounts'] = []

        history['sent_discounts'].append(discount.to_dict())

    def add_expiring_soon_alert(self, discount: DiscountInfo, history: Dict):
        """할인 종료 예정 알림 기록"""
        if 'expiring_soon_alerts' not in history:
            history['expiring_soon_alerts'] = []

        alert_record = {
            'certification_name': discount.certification_name,
            'end_date': discount.end_date,
            'sent_date': datetime.now().strftime('%Y-%m-%d')
        }

        history['expiring_soon_alerts'].append(alert_record)

    def get_expiring_soon_discounts(self, history: Dict) -> List[Dict]:
        """1주일 내 만료 예정인 할인 정보 반환"""
        expiring_discounts = []
        sent_discounts = history.get('sent_discounts', [])

        today = datetime.now().date()
        week_later = today + timedelta(days=7)

        for discount in sent_discounts:
            end_date_str = discount.get('end_date')
            if not end_date_str:
                continue

            try:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                if today <= end_date <= week_later:
                    # 이미 만료 예정 알림을 보냈는지 확인
                    temp_discount = DiscountInfo(
                        certification_name=discount['certification_name'],
                        discount_type=discount['discount_type'],
                        discount_value=discount['discount_value'],
                        original_price=discount['original_price'],
                        discounted_price=discount['discounted_price'],
                        start_date=discount['start_date'],
                        end_date=discount['end_date'],
                        source_url=discount['source_url'],
                        description=discount['description'],
                        found_date=discount['found_date']
                    )

                    if not self.is_expiring_soon_already_sent(temp_discount, history):
                        expiring_discounts.append(discount)

            except ValueError:
                continue

        return expiring_discounts

    def cleanup_old_records(self, history: Dict, days_to_keep: int = 90):
        """90일 이상 된 기록 정리"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)

        # 오래된 할인 기록 제거
        if 'sent_discounts' in history:
            history['sent_discounts'] = [
                discount for discount in history['sent_discounts']
                if self._is_recent_record(discount.get('found_date'), cutoff_date)
            ]

        # 오래된 만료 예정 알림 제거
        if 'expiring_soon_alerts' in history:
            history['expiring_soon_alerts'] = [
                alert for alert in history['expiring_soon_alerts']
                if self._is_recent_record(alert.get('sent_date'), cutoff_date)
            ]

    def _is_recent_record(self, date_str: str, cutoff_date: datetime) -> bool:
        """기록이 최근 것인지 확인"""
        if not date_str:
            return False

        try:
            record_date = datetime.strptime(date_str, '%Y-%m-%d')
            return record_date >= cutoff_date
        except ValueError:
            return False