"""✏️ 세종대 입시봇 설정 — 미니 프로젝트에서는 이 파일 하나만 고칩니다

   이 봇(bot_graph.py · slack_agent_bot.py)은 «무엇을 찾아 답하는 봇인가» 를 전부 여기서 읽습니다.
   이 파일은 세종대학교 2027학년도 수시모집요강(my_data/ 의 PDF)을 읽는 봇의 값입니다.

     ① my_data/ 에 모집요강 PDF 를 넣는다
     ② python build_my_index.py --show   → 청크 수 · metadata 확인 (캡처 ①)
     ③ python build_my_index.py          → index_my/ 가 생긴다
     ④ python bot_graph.py               → 터미널에서 먼저 확인 (캡처 ②)
     ⑤ python slack_agent_bot.py         → 슬랙에서 (캡처 ③)

  ⚠️ 아래 글자 안에 중괄호를 쓰지 마세요 — 프롬프트 틀(ChatPromptTemplate)이 변수로 읽습니다.
"""

import os
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ── ✏️ ① 인덱스 — build_my_index.py 가 만든 폴더 (이 폴더 기준 경로) ─────────────
INDEX = os.getenv("BOT_INDEX", "index_my")
INDEX_DIR = (HERE / INDEX).resolve()

# ── ✏️ ② 무엇을 하는 봇인가 ──────────────────────────────────────────────
USE_RAG = True   # 모집요강에서 찾아 답하는 갈래 (② Agentic RAG)
USE_MCP = True   # 일정 · 메모 도구 갈래 (③ MCP 도구 + 승인)

BOT_INTRO = "세종대 입시 안내 봇"                  # 도움말 · 사용법 첫 줄
TOPIC = "입시"                                    # 분류 갈래 이름 («도구» «도움말» «일반» 과 겹치면 안 됨)
TOPIC_DESC = ("세종대학교 2027학년도 수시모집요강(전형별 지원자격 · 전형요소 · 수능최저학력기준 · 제출서류 · "
              "모집인원 · 선발방법 · 전형료 · 등록 · 유의사항 등)을 찾아봐야 답할 수 있는 질문")
TOPIC_EXAMPLES = [                                # 분류 예시 — 헷갈리는 구어체를 넣을수록 좋다 (12주차)
    "지역균형은 어떤 학생이 지원할 수 있어?",
    "특성화고 나오면 지역균형 못 넣어?",
    "면접형은 수능최저 있어?",
]
DOC_NAME = "세종대 수시모집요강"                   # 프롬프트 속 «어디에서 찾나» · «…에서 찾지 못했습니다»
REWRITE_HINT = "입시 용어(지역균형 · 세종인재 · 논술우수자 · 수능최저학력기준 · 학생부교과 · 학생부종합 · 서류평가 · 면접 등)"
REWRITE_EXAMPLE = "'특성화고도 지역균형 돼?' → '지역균형 전형의 지원자격에서 특성화고 출신자는 지원할 수 있나요?'"
CITE_EXAMPLE = "모집요강 p.36"                    # 답 끝에 밝힐 출처의 예 (파일 이름 · 쪽 …)
TOPIC_HELP = "세종대 수시 전형의 지원자격 · 수능최저 · 제출서류 · 면접을 물으면 모집요강 PDF 에서 찾아 근거 쪽과 함께 답합니다"

# 터미널 데모 질문 — (스레드, 질문). 같은 스레드에서 이어 묻는 줄을 꼭 넣으세요 (① 기억 확인)
DEMO = [
    ("thread-A", "세종인재 면접형은 면접을 몇 분 봐요?"),
    ("thread-A", "그럼 수능최저는 있어요?"),
    ("thread-B", "안녕하세요!"),
    ("thread-B", "최초합격자 발표까지 며칠 남았어?"),          # ③ MCP 도구 get_admission_schedule
    ("thread-B", "메모 남겨줘: 논술 11월 28일 지원 고민"),      # ③ 쓰기 도구 → 승인
    ("thread-B", "내 메모 보여줘"),
]


# ── 출처 한 줄 — 슬랙 답 아래 «📚 근거» 에 쓰인다 (10주차 metadata 의 회수) ───────────
def source_label(doc) -> str:
    """metadata 로 «어디서 왔나» 한 줄을 만든다.

    PDF 인덱스(build_my_index.py): source(파일 이름) · page(PDF 쪽, 1부터)
    MD · CSV 인덱스: title(제목) · row(CSV 행) 도 함께 쓴다
    """
    m = doc.metadata
    head = m.get("article") or m.get("title") or m.get("chapter") or ""
    where = m.get("source", "?")
    if "page" in m:
        where += f" p.{m['page']}"
    if "row" in m:
        where += f" 행{m['row']}"
    return f"{head} · {where}" if head else where
