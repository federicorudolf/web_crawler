"""Email outreach via SendGrid — sends before/after landing page comparisons."""

import base64
import logging
from datetime import datetime, timezone
from pathlib import Path

import typer
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import (
    Attachment,
    ContentId,
    Disposition,
    FileContent,
    FileName,
    FileType,
    Mail,
)
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from autolanding.config.paths import results_dir_for
from autolanding.config.settings import settings
from autolanding.db.models import (
    Business,
    BusinessStatus,
    LandingPage,
    OutreachAttempt,
)
from autolanding.db.session import get_session

logger = logging.getLogger(__name__)
app = typer.Typer()


def _make_attachment(filepath: Path, content_id: str) -> Attachment | None:
    if not filepath.exists():
        logger.warning("Screenshot not found: %s", filepath)
        return None
    encoded = base64.b64encode(filepath.read_bytes()).decode("ascii")
    attachment = Attachment()
    attachment.file_content = FileContent(encoded)
    attachment.file_type = FileType("image/png")
    attachment.file_name = FileName(filepath.name)
    attachment.disposition = Disposition("inline")
    attachment.content_id = ContentId(content_id)
    return attachment


def _build_html_body(business_name: str, deploy_url: str, place_id: str) -> str:
    return f"""\
<html>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
  <h2>Hola! Somos del equipo de AutoLanding</h2>
  <p>
    Estuvimos viendo la web de <strong>{business_name}</strong> y creemos que
    podemos ayudarlos a conseguir más clientes con una página moderna y optimizada.
  </p>
  <p>Les armamos una versión mejorada para que vean la diferencia:</p>

  <table width="100%" cellpadding="10">
    <tr>
      <td align="center" width="50%">
        <p><strong>Antes</strong></p>
        <img src="cid:before_screenshot" alt="Sitio actual"
             style="max-width:100%; border:1px solid #ddd; border-radius:8px;" />
      </td>
      <td align="center" width="50%">
        <p><strong>Después</strong></p>
        <img src="cid:after_screenshot" alt="Sitio mejorado"
             style="max-width:100%; border:1px solid #ddd; border-radius:8px;" />
      </td>
    </tr>
  </table>

  <p style="text-align:center; margin-top:24px;">
    <a href="{deploy_url}"
       style="background:#2563eb; color:white; padding:14px 28px;
              text-decoration:none; border-radius:8px; font-size:16px;">
      Ver la nueva web
    </a>
  </p>

  <p style="margin-top:24px;">
    Si te interesa quedártela, respondé este mail y lo coordinamos.
  </p>
  <p>Saludos!</p>
</body>
</html>"""


def send_to_business(business_id: int) -> None:
    """Send outreach email to a single business."""
    with get_session() as session:
        biz = session.execute(
            select(Business)
            .options(joinedload(Business.landing_page))
            .where(Business.id == business_id)
        ).scalar_one_or_none()

        if not biz:
            logger.warning("Business %d not found", business_id)
            return
        if not biz.email:
            logger.warning("Business %d has no email", business_id)
            return
        if not biz.landing_page:
            logger.warning("Business %d has no landing page", business_id)
            return

        landing = biz.landing_page
        subject = f"Hicimos una nueva web para {biz.name}"
        html_body = _build_html_body(biz.name, landing.deploy_url, biz.place_id)

        message = Mail(
            from_email=settings.sendgrid_from_email,
            to_emails=biz.email,
            subject=subject,
            html_content=html_body,
        )

        rdir = results_dir_for(biz.name)
        before_attach = _make_attachment(rdir / "current.png", "before_screenshot")
        after_attach = _make_attachment(rdir / "proposal.png", "after_screenshot")
        if before_attach:
            message.add_attachment(before_attach)
        if after_attach:
            message.add_attachment(after_attach)

        try:
            sg = SendGridAPIClient(settings.sendgrid_api_key)
            resp = sg.send(message)
            logger.info(
                "  Email sent to %s (status %d)", biz.email, resp.status_code
            )
        except Exception:
            logger.exception("  Failed to send email to %s", biz.email)
            return

        session.add(
            OutreachAttempt(
                business_id=business_id,
                email_to=biz.email,
                sent_at=datetime.now(timezone.utc),
            )
        )
        biz.status = BusinessStatus.outreach_sent


def run_batch(limit: int | None = None) -> None:
    """Send outreach to all generated businesses with emails."""
    with get_session() as session:
        q = (
            select(Business.id)
            .join(LandingPage)
            .where(Business.status == BusinessStatus.generated)
            .where(Business.email.isnot(None))
        )
        if limit:
            q = q.limit(limit)
        ids = [row[0] for row in session.execute(q).all()]

    if not ids:
        logger.info("No businesses ready for outreach")
        return

    logger.info("Sending outreach to %d businesses", len(ids))
    for bid in ids:
        try:
            send_to_business(bid)
        except Exception:
            logger.exception("Error sending outreach for business %d", bid)
    logger.info("Done")


@app.command()
def run(
    send: bool = typer.Option(False, "--run", help="Send outreach to all ready businesses"),
    limit: int | None = typer.Option(None, "--limit", help="Max emails to send"),
    business_id: int | None = typer.Option(None, "--business-id", help="Send to one business"),
) -> None:
    """Email outreach CLI."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    if business_id:
        send_to_business(business_id)
    elif send:
        run_batch(limit)
    else:
        typer.echo("Specify --run [--limit N] or --business-id ID")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
