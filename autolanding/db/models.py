import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    ARRAY,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class BusinessStatus(str, enum.Enum):
    new = "new"
    crawled = "crawled"
    analyzed = "analyzed"
    generated = "generated"
    outreach_sent = "outreach_sent"
    converted = "converted"


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    place_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    address: Mapped[str] = mapped_column(String(500))
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    website_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    has_website: Mapped[bool] = mapped_column(Boolean, default=False)

    status: Mapped[BusinessStatus] = mapped_column(
        Enum(BusinessStatus, name="business_status", native_enum=False),
        default=BusinessStatus.new,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    crawl_result: Mapped[Optional["CrawlResult"]] = relationship(
        back_populates="business", uselist=False
    )
    ux_analysis: Mapped[Optional["UxAnalysis"]] = relationship(
        back_populates="business", uselist=False
    )
    landing_page: Mapped[Optional["LandingPage"]] = relationship(
        back_populates="business", uselist=False
    )
    outreach_attempts: Mapped[list["OutreachAttempt"]] = relationship(back_populates="business")

    def __repr__(self) -> str:
        return f"<Business(id={self.id}, name={self.name!r}, status={self.status.value!r})>"


class CrawlResult(Base):
    __tablename__ = "crawl_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), unique=True, index=True
    )
    raw_html: Mapped[str] = mapped_column(Text)
    visible_text: Mapped[str] = mapped_column(Text)
    screenshot_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    emails_found: Mapped[Optional[list[str]]] = mapped_column(
        ARRAY(String), nullable=True
    )
    crawled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    business: Mapped["Business"] = relationship(back_populates="crawl_result")

    def __repr__(self) -> str:
        return f"<CrawlResult(id={self.id}, business_id={self.business_id})>"


class UxAnalysis(Base):
    __tablename__ = "ux_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), unique=True, index=True
    )
    issues: Mapped[str] = mapped_column(Text)
    recommendations: Mapped[str] = mapped_column(Text)
    v0_prompt: Mapped[str] = mapped_column(Text)
    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    business: Mapped["Business"] = relationship(back_populates="ux_analysis")

    def __repr__(self) -> str:
        return f"<UxAnalysis(id={self.id}, business_id={self.business_id})>"


class LandingPage(Base):
    __tablename__ = "landing_pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), unique=True, index=True
    )
    raw_html: Mapped[str] = mapped_column(Text)
    deploy_path: Mapped[str] = mapped_column(String(500))
    deploy_url: Mapped[str] = mapped_column(String(500))
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    business: Mapped["Business"] = relationship(back_populates="landing_page")

    def __repr__(self) -> str:
        return f"<LandingPage(id={self.id}, business_id={self.business_id})>"


class OutreachAttempt(Base):
    __tablename__ = "outreach_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), index=True
    )
    email_to: Mapped[str] = mapped_column(String(255))
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    opened_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    replied_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    converted: Mapped[bool] = mapped_column(Boolean, default=False)

    business: Mapped["Business"] = relationship(back_populates="outreach_attempts")

    def __repr__(self) -> str:
        return f"<OutreachAttempt(id={self.id}, business_id={self.business_id})>"
