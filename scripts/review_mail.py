"""AI Weekly 메일 발송 (Gmail SMTP)

사용 예:
  python3 scripts/review_mail.py --repo owner/name --sha <commit> --pr-url <url> 2026-w48
  python3 scripts/review_mail.py --repo owner/name --sha <commit> --site-url <url> 2026-w48   # 발행본 링크로 테스트

환경변수 (GitHub Secrets에서 주입):
  GMAIL_ADDRESS       보내는 Gmail 주소
  GMAIL_APP_PASSWORD  Gmail 앱 비밀번호 (16자리)
  MAIL_TO             받는 주소 (선택, 없으면 GMAIL_ADDRESS로 보냄. 여러 명이면 쉼표로 구분)
"""
import argparse
import glob
import html
import os
import re
import smtplib
import ssl
import sys
from email.message import EmailMessage


def meta(page: str, prop: str) -> str:
    m = re.search(r'<meta property="%s" content="([^"]*)"' % re.escape(prop), page)
    return html.unescape(m.group(1)) if m else ""


def build(issue: str, repo: str, sha: str, pr_url: str, site_url: str, published: bool = False):
    page = open(f"site/issues/{issue}/index.html", encoding="utf-8").read()
    title = meta(page, "og:title") or issue
    desc = meta(page, "og:description")
    cards = sorted(glob.glob(f"site/issues/{issue}/card_*.png"))
    raw = f"https://raw.githubusercontent.com/{repo}/{sha}/site/issues/{issue}"

    if pr_url:
        subject = f"[AI Weekly] 검토 요청: {title}"
        intro = "이번 호 초안이 준비됐어요. 카드와 출처를 확인한 뒤 PR에서 <b>Merge pull request</b>를 누르면 웹사이트에 배포돼요."
        button = ("PR에서 검토하고 Merge하기", pr_url)
    elif published:
        subject = f"[AI Weekly] 발행 완료: {title}"
        intro = "이번 호가 웹사이트에 발행됐어요. 아래 버튼으로 보거나, 링크를 복사해 공유할 수 있어요."
        button = ("발행된 카드뉴스 보기", site_url.rstrip("/") + f"/issues/{issue}/")
    else:
        subject = f"[AI Weekly] {title}"
        intro = "AI Weekly 메일 테스트예요. 아래 버튼으로 이번 호를 볼 수 있어요."
        button = ("웹에서 보기", site_url.rstrip("/") + f"/issues/{issue}/")

    imgs = "".join(
        f'<img src="{raw}/{os.path.basename(c)}" width="270" '
        f'style="width:270px;max-width:48%;border-radius:8px;margin:0 6px 12px 0;vertical-align:top" alt="">'
        for c in cards
    )
    body = f"""<!DOCTYPE html><html><body style="margin:0;background:#f4f5f7;font-family:-apple-system,'Apple SD Gothic Neo','Malgun Gothic',sans-serif">
<div style="max-width:600px;margin:0 auto;padding:28px 20px">
  <p style="margin:0;color:#6b7280;font-size:13px;font-weight:700">AI WEEKLY · {html.escape(issue)}</p>
  <h1 style="margin:8px 0 6px;font-size:22px;color:#111827">{html.escape(title)}</h1>
  <p style="margin:0 0 18px;color:#4b5563;font-size:14px;line-height:1.6">{html.escape(desc)}</p>
  <p style="margin:0 0 20px;color:#111827;font-size:15px;line-height:1.7">{intro}</p>
  <a href="{html.escape(button[1])}" style="display:inline-block;background:#0D111C;color:#C8FF3D;text-decoration:none;font-weight:800;font-size:15px;padding:14px 22px;border-radius:10px">{button[0]} →</a>
  <div style="margin-top:26px">{imgs}</div>
  <p style="margin-top:18px;color:#9ca3af;font-size:12px">이 메일은 GitHub Actions가 자동으로 보냈어요.</p>
</div></body></html>"""
    text = f"{title}\n{desc}\n\n{button[0]}: {button[1]}\n"
    return subject, text, body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("issues", nargs="+")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--pr-url", default="")
    ap.add_argument("--site-url", default="")
    ap.add_argument("--published", action="store_true", help="발행 완료 메일로 보내기")
    a = ap.parse_args()

    # 공백(줄바꿈, 줄바꿈 없는 공백 등 포함)을 모두 제거
    addr = re.sub(r"\s+", "", os.environ.get("GMAIL_ADDRESS", ""))
    pw = re.sub(r"\s+", "", os.environ.get("GMAIL_APP_PASSWORD", ""))
    if not addr or not pw:
        print("Gmail 비밀값이 없어 메일을 건너뜁니다.")
        return 0
    to = [t.strip() for t in (os.environ.get("MAIL_TO") or addr).split(",") if t.strip()]

    # 값은 출력하지 않고 형식만 점검
    print(f"[점검] 주소 형식: {'OK' if re.fullmatch(r'[^@]+@[^@]+\.[^@]+', addr) else '이상함'}"
          f" / gmail.com 주소: {'예' if addr.lower().endswith(('@gmail.com', '@googlemail.com')) else '아니오'}")
    print(f"[점검] 앱 비밀번호: 길이 {len(pw)}자 (정상은 16자), "
          f"영문 소문자만: {'예' if re.fullmatch(r'[a-z]+', pw) else '아니오'}, "
          f"ASCII 외 문자 포함: {'예' if any(ord(c) > 127 for c in pw) else '아니오'}")

    s = None
    errors = []
    for port in (465, 587):
        try:
            if port == 465:
                s = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=30)
            else:
                s = smtplib.SMTP("smtp.gmail.com", 587, timeout=30)
                s.starttls(context=ssl.create_default_context())
            s.login(addr, pw)
            print(f"Gmail 로그인 성공 (포트 {port})")
            break
        except Exception as e:  # noqa: BLE001
            errors.append(f"포트 {port}: {type(e).__name__}: {e}")
            s = None
    if s is None:
        print("Gmail 로그인 실패:\n  " + "\n  ".join(errors))
        return 1

    with s:
        for issue in a.issues:
            subject, text, body = build(issue, a.repo, a.sha, a.pr_url, a.site_url, a.published)
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = f"AI Weekly <{addr}>"
            msg["To"] = ", ".join(to)
            msg.set_content(text)
            msg.add_alternative(body, subtype="html")
            s.send_message(msg)
            print(f"메일 발송 완료: {issue} → 수신자 {len(to)}명")
    return 0


if __name__ == "__main__":
    sys.exit(main())
