import csv
from typing import List, Dict, Any
from dataclasses import dataclass
import logging

@dataclass
class Certification:
    name: str
    support_amount: str
    exam_fee: str
    difficulty_period: str
    pass_rate: str
    description: str

    def get_search_category(self) -> str:
        """자격증 카테고리를 반환하여 적절한 검색 쿼리 선택"""
        name_lower = self.name.lower()

        if 'aws' in name_lower:
            return 'aws'
        elif 'ocp' in name_lower or 'oracle' in name_lower:
            return 'oracle'
        elif 'pmp' in name_lower:
            return 'pmp'
        elif 'google cloud' in name_lower or 'gcp' in name_lower:
            return 'google_cloud'
        else:
            # 한국 자격증 (정보처리기사, 기술사 등)
            return 'korean_certs'

class CertificationParser:
    def __init__(self, csv_file_path: str):
        self.csv_file_path = csv_file_path
        self.logger = logging.getLogger(__name__)

    def parse_certifications(self) -> List[Certification]:
        """CSV 파일에서 자격증 정보를 파싱"""
        try:
            certifications = []

            with open(self.csv_file_path, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)

                for row in csv_reader:
                    cert = Certification(
                        name=str(row['자격증명']).strip(),
                        support_amount=str(row['지원금']).strip(),
                        exam_fee=str(row['응시비']).strip(),
                        difficulty_period=str(row['난이도/준비기간']).strip(),
                        pass_rate=str(row['합격률']).strip(),
                        description=str(row['자격증 설명']).strip()
                    )
                    certifications.append(cert)

            self.logger.info(f"Successfully parsed {len(certifications)} certifications")
            return certifications

        except Exception as e:
            self.logger.error(f"Error parsing certifications: {e}")
            raise

    def get_certification_by_name(self, certifications: List[Certification], name: str) -> Certification:
        """이름으로 자격증 정보 검색"""
        for cert in certifications:
            if name.lower() in cert.name.lower():
                return cert
        raise ValueError(f"Certification '{name}' not found")

    def format_certification_info(self, cert: Certification) -> str:
        """자격증 정보를 이메일용 포맷으로 변환"""
        return f"""
📋 **{cert.name}**
💰 지원금: {cert.support_amount}
💵 응시비: {cert.exam_fee}
📚 난이도/기간: {cert.difficulty_period}
📊 합격률: {cert.pass_rate}
📝 설명: {cert.description}
"""