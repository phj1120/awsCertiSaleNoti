# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a complete AWS certification discount notification service that automatically monitors exam fee discounts for company-supported certifications and sends email notifications. The service runs as a scheduled batch job using GitHub Actions.

## Architecture

The project is a fully implemented batch notification system with the following components:

- **Data Source**: `docs/자격증 목록.csv` contains 14 target certifications with support amounts, exam fees, and descriptions
- **AI-Powered Detection**: Uses Perplexity API for real-time search and Gemini AI for information extraction
- **Batch Processing**: Scheduled to run daily at 7 AM KST via GitHub Actions
- **Email Notification**: Sends HTML-formatted discount information and expiration alerts
- **History Management**: Prevents duplicate notifications and tracks expiring discounts
- **Error Handling**: Auto-creates GitHub Issues on failures

## Technology Stack

- **Language**: Python 3.11+
- **AI APIs**: Perplexity API (search), Google Gemini API (analysis)
- **Email**: SMTP with Gmail
- **Automation**: GitHub Actions
- **Data**: CSV parsing, JSON history storage

## Development Commands

### Testing and Development
```bash
# Install dependencies
pip install -r requirements.txt

# Test configuration and basic functionality
python test_config.py

# Run full discount detection (requires API keys)
python main.py

# Manual testing of specific components
python -c "from src.certification_parser import CertificationParser; print(len(CertificationParser('docs/자격증 목록.csv').parse_certifications()))"
```

### Configuration
- **Local**: Create `.env` file with API keys and email credentials
- **Production**: Set GitHub Secrets for PERPLEXITY_API_KEY, GEMINI_API_KEY, EMAIL_USER, EMAIL_PASSWORD
- **Email Recipients**: Modify `config.json` email_recipients array

## File Structure

```
awsCertiSaleNoti/
├── .github/workflows/check-discounts.yml  # GitHub Actions workflow
├── src/
│   ├── config.py                          # Configuration management
│   ├── certification_parser.py            # CSV parsing with categorization
│   ├── discount_detector.py               # AI-powered discount detection
│   ├── history_manager.py                 # Duplicate prevention & expiration tracking
│   └── email_notifier.py                  # HTML email notifications
├── docs/
│   ├── requirements.md                    # Original requirements (Korean)
│   └── 자격증 목록.csv                    # 14 monitored certifications
├── data/                                  # Auto-generated history files
├── config.json                           # Main configuration
├── main.py                               # Entry point
├── test_config.py                        # Configuration tester
└── requirements.txt                      # Python dependencies
```

## Key Features Implemented

1. **Smart Categorization**: Automatically categorizes certifications (aws, oracle, pmp, korean_certs, google_cloud) for targeted searches
2. **Duplicate Prevention**: Tracks sent notifications in `data/discount_history.json`
3. **Expiration Alerts**: Sends warnings 1 week before discount expiration
4. **Error Recovery**: Creates GitHub Issues with detailed error information
5. **Comprehensive Logging**: All operations logged with timestamps
6. **HTML Email Templates**: Rich formatting with discount details and source links

## Target Certifications (14 total)

- **AWS (7)**: Solutions Architect (Assoc/Pro), SysOps Admin, Developer, DevOps Engineer, Advanced Networking, Database Specialty
- **Korean National (4)**: 정보처리기사, 정보관리기술사, 전자계산조작운용기술사, 국가공인 SQL 전문가
- **International (3)**: Oracle OCP, PMP, Google Cloud Professional

## Troubleshooting

### Common Issues
- **Module Import Errors**: Run `pip install -r requirements.txt`
- **API Key Errors**: Check `.env` file or GitHub Secrets
- **Email Failures**: Verify Gmail app password setup
- **CSV Parsing**: Ensure UTF-8 encoding

### Debugging
- Use `test_config.py` for basic functionality verification
- Check `logs/app.log` for detailed execution logs
- Monitor GitHub Actions logs for production issues

## Maintenance

- **Monthly**: Check API usage limits (Gemini: 60 calls/month free)
- **Quarterly**: Review and update search queries in `config.json`
- **As needed**: Add new certifications to CSV file
- **Monitor**: GitHub Issues for automated error reports

The system is production-ready and requires only API key configuration to start monitoring discounts.