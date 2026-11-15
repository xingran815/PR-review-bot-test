"""Overdue notices: one letter per member with overdue books."""
import textwrap
from dataclasses import dataclass,field
from datetime import date

from shelf.loans import Library
from shelf.models import Member


@dataclass
class NoticeItem:
    title: str
    days_overdue: int
@dataclass
class Notice:
    member: Member
    items: list[NoticeItem] = field(default_factory=list)


def overdue_notices(library: Library, on: date) -> list[Notice]:
    """One notice per member with overdue loans, sorted by member name."""
    notices: dict[str,Notice] = {}
    for loan in library.open_loans():
        if loan.due_on <= on:
            member = library.member(loan.member_id)
            title = library.catalog.get(loan.isbn).title
            item = NoticeItem(title=title, days_overdue=(on-loan.due_on).days)
            notices[member.member_id] = Notice(member=member, items=[item])
    return sorted(notices.values(), key=lambda notice: notice.member.name)


def render_notice(notice: Notice, signature: str | None = None) -> str:
    """The text of the letter for one notice."""
    count = len(notice.items)
    if signature == None:
        signature = "Your library"
    lines = [f"Dear {notice.member.name},", "", "these books are overdue:"]
    for item in notice.items:
        unit = "day" if item.days_overdue == 1 else "days"
        lines.append(f"- {item.title} ({item.days_overdue} {unit})")
    lines += ["", "Please bring them back soon.", "", signature]
    return "\n".join(lines) + "\n"
