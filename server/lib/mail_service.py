"""邮件发送服务：SMTP 封装（Magic Link 用）。"""
from __future__ import annotations

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr

from server.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_ENABLED


def send_magic_link_email(to_email: str, login_url: str) -> None:
    """发送 Magic Link 登录邮件。"""
    if not SMTP_ENABLED:
        raise RuntimeError("SMTP 未配置，请在 .env 中设置 SMTP_USER 和 SMTP_PASS")

    subject = "萌宠档案 — 登录链接"
    html = f"""\
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 480px; margin: 0 auto; padding: 32px 16px;">
  <div style="text-align: center; margin-bottom: 24px;">
    <div style="font-size: 24px; font-weight: 700; color: #103a5e;">萌宠档案</div>
    <div style="font-size: 13px; color: #8a9bae; margin-top: 4px;">每只鹦鹉的成长故事本</div>
  </div>
  <div style="background: rgba(255,255,255,0.85); border-radius: 16px; padding: 24px; box-shadow: 0 2px 12px rgba(0,0,0,0.06);">
    <p style="font-size: 15px; color: #333; margin: 0 0 16px;">你正在使用邮箱链接登录，点击下方按钮继续：</p>
    <a href="{login_url}"
       style="display: block; width: 100%; text-align: center; padding: 12px 0;
              background: linear-gradient(135deg, #43a7c7, #2d8ea8); color: #fff;
              border-radius: 10px; text-decoration: none; font-size: 15px; font-weight: 600;">
      点击登录
    </a>
    <p style="font-size: 12px; color: #999; margin: 16px 0 0; line-height: 1.6;">
      链接 15 分钟内有效，且只能使用一次。<br>
      如果不是你本人操作，请忽略此邮件。
    </p>
  </div>
</div>"""

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = formataddr(("萌宠档案", SMTP_USER))
    msg["To"] = to_email
    msg.attach(MIMEText(html, "html", "utf-8"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context) as server:
        server.login(SMTP_USER, SMTP_PASS)
        server.sendmail(SMTP_USER, [to_email], msg.as_string())
