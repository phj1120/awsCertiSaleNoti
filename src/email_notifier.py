import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from datetime import datetime
from src.config import config
from src.discount_detector import DiscountInfo

class EmailNotifier:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def create_discount_email(self, discounts: List[DiscountInfo]) -> str:
        """새로운 할인 정보 이메일 내용 생성"""
        html_content = f"""
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
                .discount-item {{ border: 1px solid #ddd; margin: 15px 0; padding: 15px; border-radius: 5px; }}
                .discount-value {{ color: #e74c3c; font-weight: bold; font-size: 1.2em; }}
                .cert-name {{ color: #2c3e50; font-weight: bold; font-size: 1.1em; }}
                .footer {{ margin-top: 30px; padding: 15px; background-color: #f8f9fa; text-align: center; }}
                .source {{ font-size: 0.9em; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🎉 자격증 할인 정보 알림</h1>
                <p>새로운 할인 정보가 발견되었습니다!</p>
            </div>

            <div style="padding: 20px;">
                <p>안녕하세요,</p>
                <p>회사 지원 자격증 중 <strong>{len(discounts)}개</strong>의 할인 정보를 발견했습니다:</p>
        """

        for discount in discounts:
            # 할인 종료일까지 남은 일수 계산
            days_left = ""
            if discount.end_date:
                try:
                    end_date = datetime.strptime(discount.end_date, '%Y-%m-%d')
                    days_remaining = (end_date.date() - datetime.now().date()).days
                    if days_remaining > 0:
                        days_left = f"⏰ {days_remaining}일 남음"
                    else:
                        days_left = "⚠️ 종료 임박"
                except ValueError:
                    pass

            html_content += f"""
                <div class="discount-item">
                    <div class="cert-name">📋 {discount.certification_name}</div>
                    <div class="discount-value">💰 {discount.discount_value} 할인</div>

                    <p><strong>원래 가격:</strong> {discount.original_price}</p>
                    <p><strong>할인 가격:</strong> {discount.discounted_price}</p>

                    {f'<p><strong>할인 기간:</strong> {discount.start_date} ~ {discount.end_date} {days_left}</p>' if discount.end_date else ''}

                    <p><strong>상세 내용:</strong> {discount.description}</p>

                    {f'<p class="source"><strong>출처:</strong> <a href="{discount.source_url}">{discount.source_url}</a></p>' if discount.source_url else ''}
                </div>
            """

        html_content += """
                <div class="footer">
                    <p>🤖 이 메일은 AWS 자격증 할인 알리미에서 자동으로 발송되었습니다.</p>
                    <p>할인 정보는 실시간으로 변경될 수 있으니 신청 전 해당 사이트에서 다시 한번 확인해주세요.</p>
                </div>
            </div>
        </body>
        </html>
        """

        return html_content

    def create_expiring_email(self, expiring_discounts: List[dict]) -> str:
        """할인 종료 예정 이메일 내용 생성"""
        html_content = f"""
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background-color: #ff9800; color: white; padding: 20px; text-align: center; }}
                .warning-item {{ border: 1px solid #ff9800; margin: 15px 0; padding: 15px; border-radius: 5px; background-color: #fff3cd; }}
                .cert-name {{ color: #e65100; font-weight: bold; font-size: 1.1em; }}
                .footer {{ margin-top: 30px; padding: 15px; background-color: #f8f9fa; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>⚠️ 할인 종료 예정 알림</h1>
                <p>곧 종료되는 할인 정보가 있습니다!</p>
            </div>

            <div style="padding: 20px;">
                <p>안녕하세요,</p>
                <p>다음 자격증 할인이 <strong>1주일 내에 종료</strong>됩니다:</p>
        """

        for discount in expiring_discounts:
            try:
                end_date = datetime.strptime(discount['end_date'], '%Y-%m-%d')
                days_remaining = (end_date.date() - datetime.now().date()).days

                html_content += f"""
                    <div class="warning-item">
                        <div class="cert-name">📋 {discount['certification_name']}</div>
                        <p><strong>⏰ {days_remaining}일 후 종료</strong> ({discount['end_date']})</p>
                        <p><strong>할인:</strong> {discount['discount_value']}</p>
                        <p><strong>할인 가격:</strong> {discount['discounted_price']}</p>
                        <p><strong>상세 내용:</strong> {discount['description']}</p>
                    </div>
                """
            except ValueError:
                continue

        html_content += """
                <div class="footer">
                    <p>🤖 이 메일은 AWS 자격증 할인 알리미에서 자동으로 발송되었습니다.</p>
                    <p>할인 마감 전에 서둘러 신청하세요!</p>
                </div>
            </div>
        </body>
        </html>
        """

        return html_content

    def send_email(self, subject: str, html_content: str) -> bool:
        """이메일 발송"""
        try:
            # SMTP 서버 연결
            server = smtplib.SMTP(config.smtp_server, config.smtp_port)
            server.starttls()
            server.login(config.email_user, config.email_password)

            for recipient in config.email_recipients:
                # 이메일 메시지 생성
                msg = MIMEMultipart('alternative')
                msg['Subject'] = subject
                msg['From'] = f"{config.sender_name} <{config.email_user}>"
                msg['To'] = recipient

                # HTML 내용 추가
                html_part = MIMEText(html_content, 'html', 'utf-8')
                msg.attach(html_part)

                # 이메일 발송
                server.send_message(msg)
                self.logger.info(f"Email sent successfully to {recipient}")

            server.quit()
            return True

        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False

    def send_discount_notifications(self, discounts: List[DiscountInfo]) -> bool:
        """할인 정보 알림 이메일 발송"""
        if not discounts:
            self.logger.info("No discounts to notify")
            return True

        subject = f"🎉 자격증 할인 정보 {len(discounts)}건 발견! ({datetime.now().strftime('%Y-%m-%d')})"
        html_content = self.create_discount_email(discounts)

        return self.send_email(subject, html_content)

    def send_expiring_notifications(self, expiring_discounts: List[dict]) -> bool:
        """할인 종료 예정 알림 이메일 발송"""
        if not expiring_discounts:
            self.logger.info("No expiring discounts to notify")
            return True

        subject = f"⚠️ 할인 종료 예정 알림 {len(expiring_discounts)}건 ({datetime.now().strftime('%Y-%m-%d')})"
        html_content = self.create_expiring_email(expiring_discounts)

        return self.send_email(subject, html_content)