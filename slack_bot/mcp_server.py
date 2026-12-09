"""[13주차 · 미니 프로젝트 ③] MCP 서버 — 봇이 쓰는 «메모» 도구 세 개 (FastMCP)

   9주차 mcp_test/mcp_server.py 와 같은 모양입니다.  @mcp.tool 을 붙이면 MCP 도구가 됩니다.

       도구           하는 일                       승인
       list_notes     메모 목록 보기 (읽기)          필요 없음
       add_note       메모 하나 추가 (쓰기)          ⏸ 필요 — bot_graph.DANGEROUS
       delete_note    메모 하나 삭제 (되돌릴 수 없음)  ⏸ 필요 — bot_graph.DANGEROUS

   ★ 승인(interrupt)은 이 서버가 아니라 봇 그래프(bot_graph.py 의 tools 노드)에서 겁니다.
     MCP 서버는 «무엇을 할 수 있나» 만 내놓고, «해도 되나» 는 봇이 사람에게 묻습니다 (9주차 방어 ④).

   메모는 이 폴더의 notes.json 에 저장됩니다 (없으면 처음 쓸 때 만들어집니다).
   미니 프로젝트에서는 이 세 도구를 내 프로젝트 도구(일정 조회 · 공지 발송 · 파일 저장 …)로 바꾸면 됩니다.

  ⚠️ 이 파일은 직접 실행하지 않습니다. bot_graph.py 가 자식 프로세스로 띄우고, 끝나면 종료합니다.
  ⚠️ 이 파일에서는 print() 를 쓰지 않습니다 — stdio 전송은 표준출력이 곧 통신 통로입니다 (9주차).
"""

import json
import os
from datetime import date, datetime
from pathlib import Path

from fastmcp import FastMCP

NOTES = Path(__file__).with_name("notes.json")

mcp = FastMCP("week13-notes")


def _load() -> list[dict]:
    if not NOTES.exists():
        return []
    return json.loads(NOTES.read_text(encoding="utf-8"))


def _save(notes: list[dict]) -> None:
    NOTES.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")


@mcp.tool
def list_notes() -> str:
    """저장된 메모 목록을 번호와 함께 보여 준다."""
    notes = _load()
    if not notes:
        return "저장된 메모가 없습니다."
    return "\n".join(f"{n['id']}. {n['text']}  ({n['at']})" for n in notes)


@mcp.tool
def add_note(text: str) -> str:
    """메모 하나를 저장한다. text 는 저장할 메모 내용이다."""
    notes = _load()
    new_id = max((n["id"] for n in notes), default=0) + 1
    notes.append({"id": new_id, "text": text, "at": datetime.now().strftime("%m-%d %H:%M")})
    _save(notes)
    return f"{new_id}번 메모를 저장했습니다: {text}"


@mcp.tool
def delete_note(note_id: int) -> str:
    """번호(note_id)로 메모 하나를 삭제한다. 되돌릴 수 없다."""
    notes = _load()
    left = [n for n in notes if n["id"] != note_id]
    if len(left) == len(notes):
        return f"{note_id}번 메모가 없습니다."
    _save(left)
    return f"{note_id}번 메모를 삭제했습니다."


# ── 세종대학교 2027학년도 수시모집 전형일정 ─────────────────────────────────
# 출처: 수시모집요강 «원서접수, 전형일정 및 합격자 발표 안내» (인쇄 쪽 33). 일정은 바뀔 수 있다 — 입학안내 홈페이지 확인.
# (시작일, 끝일 또는 None, 이름, 비고)
SCHEDULE = [
    ("2026-09-08", "2026-09-11", "원서접수", "10시 ~ 18시 · 인터넷 접수만 가능"),
    ("2026-09-08", "2026-09-14", "서류제출", "등기우편 9.14 소인까지 유효"),
    ("2026-09-14", "2026-09-18", "지역균형 학교장 추천서 등록", "고교에서 등록"),
    ("2026-09-22", None, "영화예술학과 실기 고사장 발표", "연출제작 · 연기예술"),
    ("2026-09-29", None, "실기우수자 영화예술 연기예술 1단계", ""),
    ("2026-10-01", None, "실기 고사장 발표", "무용과 · 음악과 · 체육학과"),
    ("2026-10-03", None, "실기우수자 영화예술 연출제작 1단계", ""),
    ("2026-10-08", None, "항공시스템공학 특별전형 1단계 합격자 발표", ""),
    ("2026-10-13", None, "예체능특기자 체육학과 실기", ""),
    ("2026-10-16", "2026-10-18", "실기우수자 음악과 · 무용과 실기", "음악 10.17~18 · 무용 10.16~18"),
    ("2026-10-21", None, "실기우수자 영화예술 1단계 합격자 발표", ""),
    ("2026-10-23", None, "사이버국방 · 국방AI융합시스템공학 · 국방AI로봇융합공학 1단계 합격자 발표", ""),
    ("2026-10-29", "2026-10-30", "실기우수자 영화예술 연출제작 2단계", ""),
    ("2026-10-30", "2026-10-31", "실기우수자 영화예술 연기예술 2단계", ""),
    ("2026-11-04", None, "사이버국방 특별전형 면접", ""),
    ("2026-11-06", None, "실기우수자 · 예체능특기자 최초합격자 발표", "17시 이후"),
    ("2026-11-13", None, "세종인재 전형(면접형) 1단계 합격자 발표", "17시 이후"),
    ("2026-11-20", None, "논술우수자 고사장 발표", "17시 이후"),
    ("2026-11-21", None, "세종인재 전형(면접형) 면접 — 창의소프트학부", "국방AI융합 · 국방AI로봇 면접도 같은 날"),
    ("2026-11-22", None, "세종인재 전형(면접형) 면접 — 인문계열 · 자연계열", ""),
    ("2026-11-28", None, "논술우수자 논술고사 — 인문계열(09~11시) · 자유전공학부(14~16시)", ""),
    ("2026-11-29", None, "논술우수자 논술고사 — 인공지능융합대학(09~11시) · 자연과학 · 생명과학 · 공과대학(14~16시)", ""),
    ("2026-12-18", None, "수시 최초합격자 발표(기타 수시 전형)", "17시 이후 · 입학안내 홈페이지 확인 · 전화 통보 없음"),
    ("2026-12-21", "2026-12-23", "최초합격자 온라인 문서등록", "12.21 10시 ~ 12.23 16시 · 예치금 없음"),
    ("2026-12-24", "2026-12-29", "추가합격자 발표(미등록 충원)", "~ 12.29 18시"),
    ("2027-02-10", "2027-02-12", "등록금 납부", "2.10 10시 ~ 2.12 16시"),
]
_WEEK = "월화수목금토일"


def _today() -> date:
    """한국 날짜. 시연 · 시험용으로 환경 변수 ADMISSION_TODAY=YYYY-MM-DD 로 바꿀 수 있다."""
    fixed = os.getenv("ADMISSION_TODAY")
    if fixed:
        return date.fromisoformat(fixed)
    try:
        from zoneinfo import ZoneInfo

        return datetime.now(ZoneInfo("Asia/Seoul")).date()
    except Exception:  # Windows 에서 tzdata 가 없을 때
        return date.today()


def _fmt(d: date) -> str:
    return f"{d.month}.{d.day}.({_WEEK[d.weekday()]})"


@mcp.tool
def get_admission_schedule(keyword: str = "") -> str:
    """세종대 2027학년도 수시모집 전형 일정과 오늘 기준 D-Day 를 알려 준다. 읽기 전용.
    keyword 는 찾을 낱말 하나(예: 논술, 면접, 최초합격자, 문서등록, 등록금). 비우면 앞으로 남은 일정만 보여 준다."""
    today = _today()
    words = [w for w in keyword.replace(",", " ").split() if w]
    rows = []
    for start_s, end_s, name, note in SCHEDULE:
        start = date.fromisoformat(start_s)
        end = date.fromisoformat(end_s) if end_s else start
        text = f"{name} {note}"
        if words and not any(w in text for w in words):
            continue
        if today < start:
            status = "D-Day (오늘)" if (start - today).days == 0 else f"D-{(start - today).days}"
        elif today <= end:
            status = "진행 중"
        else:
            status = "종료"
        if not words and status == "종료":
            continue
        when = _fmt(start) if end == start else f"{_fmt(start)} ~ {_fmt(end)}"
        rows.append((start, f"- {name} · {when} · {status}" + (f" ({note})" if note else "")))
    if not rows:
        return f"'{keyword}' 와 맞는 일정이 없습니다. (모집요강 33쪽 «원서접수, 전형일정 및 합격자 발표 안내» 확인)"
    rows.sort(key=lambda r: r[0])
    lines = [r[1] for r in rows[:8]]
    head = f"오늘({today.isoformat()}) 기준 세종대 2027학년도 수시 일정 — 모집요강 33쪽"
    return head + "\n" + "\n".join(lines) + "\n※ 일정은 바뀔 수 있으니 입학안내 홈페이지에서 다시 확인하세요."


if __name__ == "__main__":
    mcp.run(show_banner=False)
