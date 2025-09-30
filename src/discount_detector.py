import requests
import google.generativeai as genai
import logging
import json
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
from src.certification_parser import Certification
from src.config import config

@dataclass
class DiscountInfo:
    certification_name: str
    discount_type: str  # percentage, amount, or other
    discount_value: str  # "20%", "5만원", etc.
    original_price: str
    discounted_price: str
    start_date: Optional[str]
    end_date: Optional[str]
    source_url: str
    description: str
    found_date: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            'certification_name': self.certification_name,
            'discount_type': self.discount_type,
            'discount_value': self.discount_value,
            'original_price': self.original_price,
            'discounted_price': self.discounted_price,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'source_url': self.source_url,
            'description': self.description,
            'found_date': self.found_date
        }

class DiscountDetector:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

        # Gemini AI 설정
        genai.configure(api_key=config.gemini_api_key)
        self.gemini_model = genai.GenerativeModel('gemini-pro')

    def search_with_perplexity(self, query: str) -> str:
        """퍼플렉시티 API로 실시간 검색"""
        try:
            url = "https://api.perplexity.ai/chat/completions"

            headers = {
                "Authorization": f"Bearer {config.perplexity_api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": "llama-3.1-sonar-small-128k-online",
                "messages": [
                    {
                        "role": "user",
                        "content": f"현재 진행중인 {query}에 대한 최신 정보를 찾아주세요. 할인율, 기간, 조건 등 구체적인 정보를 포함해서 알려주세요."
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.2
            }

            response = requests.post(url, headers=headers, json=data, timeout=30)
            response.raise_for_status()

            result = response.json()
            return result['choices'][0]['message']['content']

        except Exception as e:
            self.logger.error(f"Perplexity API error for query '{query}': {e}")
            return ""

    def analyze_with_gemini(self, search_result: str, cert_name: str) -> Optional[DiscountInfo]:
        """Gemini AI로 검색 결과에서 할인 정보 추출"""
        try:
            prompt = f"""
다음 검색 결과에서 '{cert_name}' 자격증의 할인 정보를 추출해주세요.

검색 결과:
{search_result}

다음 JSON 형식으로 응답해주세요. 할인 정보가 없으면 null을 반환하세요:

{{
    "has_discount": true/false,
    "discount_type": "percentage/amount/other",
    "discount_value": "할인율 또는 할인금액",
    "original_price": "원래 가격",
    "discounted_price": "할인된 가격",
    "start_date": "시작일 (YYYY-MM-DD 형식, 없으면 null)",
    "end_date": "종료일 (YYYY-MM-DD 형식, 없으면 null)",
    "source_url": "출처 URL (없으면 null)",
    "description": "할인 상세 설명"
}}
"""

            response = self.gemini_model.generate_content(prompt)
            result_text = response.text.strip()

            # JSON 추출 (```json``` 태그 제거)
            if '```json' in result_text:
                result_text = result_text.split('```json')[1].split('```')[0].strip()
            elif '```' in result_text:
                result_text = result_text.split('```')[1].strip()

            result = json.loads(result_text)

            if result.get('has_discount', False):
                return DiscountInfo(
                    certification_name=cert_name,
                    discount_type=result.get('discount_type', 'unknown'),
                    discount_value=result.get('discount_value', ''),
                    original_price=result.get('original_price', ''),
                    discounted_price=result.get('discounted_price', ''),
                    start_date=result.get('start_date'),
                    end_date=result.get('end_date'),
                    source_url=result.get('source_url', ''),
                    description=result.get('description', ''),
                    found_date=datetime.now().strftime('%Y-%m-%d')
                )

            return None

        except Exception as e:
            self.logger.error(f"Gemini analysis error for '{cert_name}': {e}")
            return None

    def detect_discounts_for_certification(self, cert: Certification) -> List[DiscountInfo]:
        """특정 자격증의 할인 정보 검색"""
        discounts = []

        # 카테고리별 검색 쿼리 선택
        category = cert.get_search_category()
        query_template = config.search_queries.get(category, config.search_queries['korean_certs'])
        query = query_template.format(cert_name=cert.name)

        self.logger.info(f"Searching discounts for: {cert.name}")

        # 퍼플렉시티로 검색
        search_result = self.search_with_perplexity(query)

        if search_result:
            # Gemini로 분석
            discount_info = self.analyze_with_gemini(search_result, cert.name)
            if discount_info:
                discounts.append(discount_info)
                self.logger.info(f"Found discount for {cert.name}: {discount_info.discount_value}")

        return discounts

    def detect_all_discounts(self, certifications: List[Certification]) -> List[DiscountInfo]:
        """모든 자격증의 할인 정보 검색"""
        all_discounts = []

        for cert in certifications:
            try:
                discounts = self.detect_discounts_for_certification(cert)
                all_discounts.extend(discounts)
            except Exception as e:
                self.logger.error(f"Error detecting discounts for {cert.name}: {e}")
                continue

        return all_discounts