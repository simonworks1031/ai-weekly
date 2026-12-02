# AI Weekly

매주 금요일, 그 주의 AI 핵심 뉴스를 카드뉴스로 정리해 웹에 올리고, 슬랙으로 링크를 공유하는 저장소예요.

## 매주 이렇게 돌아가요
1. **금요일 오전 7시 (자동, 클라우드)**: Claude가 그 주 AI 뉴스를 모으고 사실을 확인한 뒤, 초안 브랜치를 올려요.
2. **자동**: GitHub Actions가 카드 PNG를 만들고 PR을 자동으로 열어, GitHub 앱 알림(카드 미리보기 댓글)으로 검토 요청을 보내요. 메일은 보내지 않아요.
3. **사람**: PR에서 카드 이미지와 원문 링크를 확인해요.
   - 고칠 게 있으면 PR에 코멘트를 남기거나 직접 수정해요.
   - 괜찮으면 **Merge** 버튼을 눌러요.
4. **자동**: Merge되면 웹사이트에 배포되고, 그 PR에 **"✅ 발행 완료 + 이번 호 링크"** 댓글이 달리고 (폰 알림), Gmail로 **발행 완료 메일**이 와요. 슬랙을 연결하면 채널에도 링크가 올라가요.

웹사이트: https://simonworks1031.github.io/ai-weekly/

## 처음 한 번 설정
| 항목 | 위치 |
|---|---|
| GitHub Pages | Settings → Pages → Source: **GitHub Actions** |
| 슬랙 공유 채널 웹훅 | Settings → Secrets and variables → Actions → `SLACK_WEBHOOK_URL` |
| 슬랙 검토 요청 웹훅 (선택) | 같은 위치 → `SLACK_REVIEW_WEBHOOK_URL` (없으면 검토 알림만 생략) |
| Gmail 발행 완료 메일 (선택) | 같은 위치 → `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` (앱 비밀번호), `MAIL_TO` (받는 주소, 없으면 보내는 주소로) |

메일 설정은 Actions 탭 → **Test mail** → Run workflow로 확인할 수 있어요.

## 폴더
- `site/`: 배포되는 웹사이트 (`site/issues/<호 ID>/`에 각 호)
- `templates/weekly.html`: 주간호 템플릿
- `scripts/render.ps1`: 이 PC에서 PNG 미리 만들기 (`powershell -ExecutionPolicy Bypass -File .\scripts\render.ps1 2026-w49`)
- `CLAUDE.md`: Claude가 따르는 주간 발행 절차
