import argparse
import json
import os
import re
import subprocess
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

KST = timezone(timedelta(hours=9))
NOW_KST = datetime.now(KST)
OUT_DIR = Path("_research_feed")
IMG_DIR = Path("images/research-feed")

MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-4-neon")
FALLBACK_MODELS = [MODEL_NAME, "gemini-4-hydrogen", "gemini-3.8-flash"]

ARXIV_QUERIES = [
    'cat:cs.RO AND (manipulation OR grasping OR deformable OR "point cloud" OR "physical AI" OR "world model" OR VLA OR VLM)',
    'cat:cs.CV AND ("point cloud" OR "3D vision" OR "world model" OR "RGB-D" OR "embodied")',
]

AI_ROBOTICS_RSS_FEEDS = [
    ("IEEE Spectrum Robotics", "https://spectrum.ieee.org/feeds/topic/robotics.rss"),
    ("MIT News Robotics", "https://news.mit.edu/topic/mitrobotics-rss.xml"),
    ("Hugging Face Blog", "https://huggingface.co/blog/feed.xml"),
    ("BAIR Blog", "https://bair.berkeley.edu/blog/feed.xml"),
    ("NVIDIA Blog", "https://blogs.nvidia.com/feed/"),
]


def http_get(url: str, timeout: int = 30, retries: int = 3) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "nayana224-research-feed/2.1 (+https://nayana224.github.io/)"},
    )
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:
            if attempt == retries - 1:
                raise
            print(f"Fetch failed ({url}, attempt {attempt + 1}/{retries}): {exc}")
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Unreachable: {url}")


def load_existing_references() -> set[str]:
    """Collect arXiv IDs and URLs already cited in _research_feed/ to avoid duplicates."""
    seen: set[str] = set()
    if not OUT_DIR.exists():
        return seen
    arxiv_re = re.compile(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})")
    url_re = re.compile(r"https?://[^\s\)\"'>]+")
    for md_file in OUT_DIR.glob("*.md"):
        try:
            text = md_file.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for m in arxiv_re.findall(text):
            seen.add(m)
        for u in url_re.findall(text):
            seen.add(u.rstrip(".,;:"))
    return seen


def extract_arxiv_id(url: str) -> str:
    m = re.search(r"(\d{4}\.\d{4,5})", url or "")
    return m.group(1) if m else ""


def strip_html(text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", cleaned).strip()


def fetch_arxiv_papers(seen_refs: set[str], per_query: int = 15) -> list[dict]:
    papers: list[dict] = []
    seen_ids: set[str] = set()
    for query in ARXIV_QUERIES:
        params = urllib.parse.urlencode({
            "search_query": query,
            "start": 0,
            "max_results": per_query,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        })
        url = f"https://export.arxiv.org/api/query?{params}"
        try:
            xml_data = http_get(url, timeout=45, retries=3)
        except Exception as exc:
            print(f"arXiv query failed: {exc}")
            continue
        root = ET.fromstring(xml_data)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        query_count = 0
        for entry in root.findall("atom:entry", ns):
            link = (entry.findtext("atom:id", "", ns) or "").strip()
            aid = extract_arxiv_id(link)
            if aid and (aid in seen_refs or aid in seen_ids):
                continue
            if aid:
                seen_ids.add(aid)
            title = re.sub(r"\s+", " ", entry.findtext("atom:title", "", ns) or "").strip()
            summary = re.sub(r"\s+", " ", entry.findtext("atom:summary", "", ns) or "").strip()
            published = (entry.findtext("atom:published", "", ns) or "").strip()
            papers.append({
                "arxiv_id": aid,
                "title": title,
                "summary": summary,
                "link": link,
                "published": published,
            })
            query_count += 1
            if query_count >= 10:
                break
    return papers


def fetch_ai_robotics_news(seen_refs: set[str], per_feed: int = 8) -> list[dict]:
    items: list[dict] = []
    seen_links: set[str] = set()
    for source_name, feed_url in AI_ROBOTICS_RSS_FEEDS:
        try:
            xml_data = http_get(feed_url, timeout=25, retries=2)
            root = ET.fromstring(xml_data)
        except Exception as exc:
            print(f"RSS fetch failed ({source_name}): {exc}")
            continue

        entries = root.findall(".//item")
        is_atom = False
        if not entries:
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            entries = root.findall(".//atom:entry", ns)
            is_atom = True

        count = 0
        for entry in entries:
            if is_atom:
                ns = {"atom": "http://www.w3.org/2005/Atom"}
                title = strip_html(entry.findtext("atom:title", "", ns))
                link_el = entry.find("atom:link", ns)
                link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
                summary = strip_html(
                    entry.findtext("atom:summary", "", ns)
                    or entry.findtext("atom:content", "", ns)
                )[:1200]
                published = (
                    entry.findtext("atom:published", "", ns)
                    or entry.findtext("atom:updated", "", ns)
                    or ""
                ).strip()
            else:
                title = strip_html(entry.findtext("title", ""))
                link = (entry.findtext("link", "") or "").strip()
                summary = strip_html(entry.findtext("description", ""))[:1200]
                published = (entry.findtext("pubDate", "") or "").strip()

            norm_link = link.rstrip(".,;:")
            if not title or not norm_link or norm_link in seen_refs or norm_link in seen_links:
                continue
            seen_links.add(norm_link)
            items.append({
                "source": source_name,
                "title": title,
                "summary": summary,
                "link": norm_link,
                "published": published,
            })
            count += 1
            if count >= per_feed:
                break
    return items


def find_caption_hits(page, patterns: list[str]) -> list:
    """Find true figure captions (e.g. 'Figure 1.', 'Fig. 1:', or left-aligned 'Figure 1 ') rather than mid-sentence citations."""
    hits = []
    for pat in patterns:
        for sep in [".", ":", " "]:
            found = page.search_for(pat + sep)
            for r in found:
                if sep == " ":
                    # Only accept space-separated match if it starts right near left column margin
                    if r.x0 < page.rect.width * 0.18:
                        hits.append(r)
                elif r.x0 < page.rect.width * 0.60:
                    hits.append(r)
            if hits:
                return hits
    return hits


def tight_visual_bbox(page, top_min: float, bot_max: float) -> fitz.Rect | None:
    """Compute tight union bounding box of actual images and vector drawings above a caption (excludes prose/authors)."""
    w, h = page.rect.width, page.rect.height
    # Exclude arXiv vertical watermark on far left (x < 38)
    region = fitz.Rect(38, top_min, w - 24, bot_max)
    rects: list[fitz.Rect] = []
    for im in page.get_image_info():
        r = fitz.Rect(im["bbox"])
        if r.intersects(region) and r.width > 18 and r.height > 18:
            rects.append(r & region)
    for d in page.get_drawings():
        r = fitz.Rect(d["rect"])
        if not r.intersects(region):
            continue
        # Ignore full-page frames or tiny hairlines/underlines in author/header blocks
        if r.width > w * 0.94 or r.height > h * 0.85:
            continue
        if r.width < 8 and r.height < 8:
            continue
        if r.y0 >= top_min - 5 and r.y1 <= bot_max + 5:
            rects.append(r & region)

    if not rects:
        return None
    union = rects[0]
    for r in rects[1:]:
        union |= r
    # Reject tiny non-figure artifacts (e.g. text-only regions)
    if union.width < 160 or union.height < 85:
        return None
    # Include short diagram title/label text sitting immediately above or inside the figure (within 22pt)
    return fitz.Rect(
        max(36, union.x0 - 10),
        max(top_min, union.y0 - 20),
        min(w - 20, union.x1 + 10),
        min(bot_max, union.y1 + 6),
    )


def extract_pdf_figures_and_text(arxiv_id: str, date_str: str, max_figs: int = 1) -> tuple[list[tuple[str, bytes]], str]:
    """Download arXiv PDF, tightly crop the primary Figure 1 (+ smart zoomed sub-blocks), and extract intro text."""
    if not fitz or not arxiv_id:
        return [], ""

    pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    try:
        pdf_bytes = http_get(pdf_url, timeout=45, retries=2)
    except Exception as exc:
        print(f"PDF download failed ({pdf_url}): {exc}")
        return [], ""

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    saved_figs: list[tuple[str, bytes]] = []
    extracted_text_parts: list[str] = []

    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        print(f"PDF open failed ({arxiv_id}): {exc}")
        return [], ""

    try:
        for p_idx in range(min(3, len(doc))):
            extracted_text_parts.append(doc[p_idx].get_text("text"))

        # Strategy 1: True caption ('Figure 1.' / 'Fig. 1:') + tight visual bbox (excludes authors & prose!)
        chosen: list[tuple[int, fitz.Rect]] = []
        caption_groups = [["Figure 1", "Fig. 1"], ["Figure 2", "Fig. 2"]]
        for pats in caption_groups:
            if len(chosen) >= max_figs:
                break
            for p_idx in range(min(4, len(doc))):
                page = doc[p_idx]
                hits = find_caption_hits(page, pats)
                if not hits:
                    continue
                cap_rect = hits[0]
                top_min = max(36.0, cap_rect.y0 - page.rect.height * 0.58)
                bot_max = cap_rect.y0 - 4.0
                if bot_max - top_min < 90:
                    continue
                bbox = tight_visual_bbox(page, top_min, bot_max)
                if bbox is None:
                    continue
                if any(cp == p_idx and (cr & bbox).get_area() > 0.3 * bbox.get_area() for cp, cr in chosen):
                    continue
                chosen.append((p_idx, bbox))
                break

        # Strategy 2: Fallback to largest raster image bbox if no caption-backed visual figure found
        if not chosen:
            candidates: list[tuple[float, int, fitz.Rect]] = []
            for p_idx in range(min(4, len(doc))):
                page = doc[p_idx]
                page_rect = page.rect
                for img_info in page.get_image_info(xrefs=True):
                    bbox = fitz.Rect(img_info["bbox"]) & page_rect
                    if bbox.width < 180 or bbox.height < 90 or bbox.x0 < 36:
                        continue
                    score = (bbox.width * bbox.height) * (1.25 if p_idx < 2 else 1.0)
                    candidates.append((score, p_idx, bbox))
            candidates.sort(key=lambda x: x[0], reverse=True)
            if candidates:
                _, p_idx, rect = candidates[0]
                chosen.append((p_idx, rect))

        # Render full figure at 3x DPI + smart zoomed sub-blocks (horizontal split for wide figures, vertical for tall)
        for idx, (p_idx, clip) in enumerate(chosen, start=1):
            page = doc[p_idx]
            mat = fitz.Matrix(3, 3)
            pix = page.get_pixmap(clip=clip, matrix=mat, alpha=False)
            png_bytes = pix.tobytes("png")
            safe_id = arxiv_id.replace(".", "_")
            rel_path = f"/images/research-feed/{date_str}-{safe_id}-fig{idx}.png"
            out_path = IMG_DIR / f"{date_str}-{safe_id}-fig{idx}.png"
            out_path.write_bytes(png_bytes)
            saved_figs.append((rel_path, png_bytes))
            print(f"Cropped tight figure: {out_path} ({clip.width:.0f}x{clip.height:.0f})")

            # Smart sub-block crops for primary figure (snap cut line to cleanest white gutter so panels aren't sliced in half!)
            if idx == 1 and clip.width >= 280 and clip.height >= 140:
                aspect = clip.width / clip.height
                if aspect >= 1.65:
                    # Find cleanest vertical white gutter between 35% and 68% of width
                    w_px, h_px, n_ch = pix.width, pix.height, pix.n
                    samples = pix.samples
                    lo_x, hi_x = int(w_px * 0.35), int(w_px * 0.68)
                    best_x = w_px // 2
                    best_ink = float("inf")
                    for x in range(lo_x, hi_x, 2):
                        ink = 0
                        for y in range(0, h_px, 4):
                            off = (y * w_px + x) * n_ch
                            if samples[off] < 245 or samples[off + 1] < 245 or samples[off + 2] < 245:
                                ink += 1
                        if ink < best_ink:
                            best_ink = ink
                            best_x = x
                    split_x = clip.x0 + (best_x / w_px) * clip.width
                    b1_clip = fitz.Rect(clip.x0, clip.y0, split_x, clip.y1)
                    b2_clip = fitz.Rect(split_x, clip.y0, clip.x1, clip.y1)
                else:
                    # Find cleanest horizontal white gutter between 35% and 68% of height
                    w_px, h_px, n_ch = pix.width, pix.height, pix.n
                    samples = pix.samples
                    lo_y, hi_y = int(h_px * 0.35), int(h_px * 0.68)
                    best_y = h_px // 2
                    best_ink = float("inf")
                    for y in range(lo_y, hi_y, 2):
                        ink = 0
                        row_off = y * w_px * n_ch
                        for x in range(0, w_px, 4):
                            off = row_off + x * n_ch
                            if samples[off] < 245 or samples[off + 1] < 245 or samples[off + 2] < 245:
                                ink += 1
                        if ink < best_ink:
                            best_ink = ink
                            best_y = y
                    split_y = clip.y0 + (best_y / h_px) * clip.height
                    b1_clip = fitz.Rect(clip.x0, clip.y0, clip.x1, split_y)
                    b2_clip = fitz.Rect(clip.x0, split_y, clip.x1, clip.y1)
                for b_idx, b_rect in enumerate([b1_clip, b2_clip], start=1):
                    b_pix = page.get_pixmap(clip=b_rect, matrix=mat, alpha=False)
                    b_bytes = b_pix.tobytes("png")
                    b_rel = f"/images/research-feed/{date_str}-{safe_id}-fig1-block{b_idx}.png"
                    b_out = IMG_DIR / f"{date_str}-{safe_id}-fig1-block{b_idx}.png"
                    b_out.write_bytes(b_bytes)
                    saved_figs.append((b_rel, b_bytes))
                    print(f"Cropped zoomed block: {b_out}")
    finally:
        doc.close()

    intro_text = re.sub(r"\s+", " ", " ".join(extracted_text_parts))[:6000]
    return saved_figs, intro_text


def call_gemini(contents, thinking_level: str = "MEDIUM") -> str:
    api_key = os.environ["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
    last_exc: Exception | None = None
    for model_id in FALLBACK_MODELS:
        for attempt in range(2):
            try:
                cfg = types.GenerateContentConfig()
                if "gemini-4-hydrogen" in model_id:
                    cfg = types.GenerateContentConfig(
                        thinking_config=types.ThinkingConfig(thinking_level="HIGH"),
                    )
                elif "gemini-4" in model_id:
                    cfg = types.GenerateContentConfig(
                        thinking_config=types.ThinkingConfig(thinking_level=thinking_level),
                    )
                response = client.models.generate_content(
                    model=model_id,
                    contents=contents,
                    config=cfg,
                )
                text = (response.text or "").strip()
                if text.startswith("```"):
                    lines = text.splitlines()
                    if lines and lines[0].startswith("```"):
                        lines = lines[1:]
                    if lines and lines[-1].startswith("```"):
                        lines = lines[:-1]
                    text = "\n".join(lines).strip()
                return text
            except Exception as exc:
                last_exc = exc
                err_str = str(exc)
                print(f"Gemini call failed ({model_id}, attempt {attempt + 1}/2): {exc}")
                # If daily quota exceeded (429PerDay) or model not found, switch to next fallback model immediately
                if "GenerateRequestsPerDay" in err_str or "404" in err_str or "NOT_FOUND" in err_str:
                    break
                time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Gemini generation failed across all models: {last_exc}")


def select_best_paper(papers: list[dict], date_str: str) -> dict:
    """Deterministically rank candidate papers by Physical AI / Manipulation / VLA keywords (saves 1 API request/day)."""
    priority_terms = [
        ("vla", 4), ("vision-language-action", 4), ("manipulation", 3), ("grasping", 3),
        ("dexterous", 3), ("bimanual", 3), ("world model", 3), ("physical ai", 3),
        ("point cloud", 2), ("rgb-d", 2), ("3d", 2), ("sim-to-real", 2), ("isaac", 2),
        ("policy", 2), ("teleoperation", 2), ("embodied", 2),
    ]
    best_paper = papers[0]
    best_score = -1
    for idx, p in enumerate(papers[:12]):
        blob = (p["title"] + " " + p["summary"]).lower()
        score = sum(w for term, w in priority_terms if term in blob) - (idx * 0.15)
        if score > best_score:
            best_score = score
            best_paper = p
    return best_paper


def generate_research_paper_post(papers: list[dict], date_str: str, date_header: str) -> tuple[str, str]:
    paper = select_best_paper(papers, date_str)
    figs, pdf_text = extract_pdf_figures_and_text(paper["arxiv_id"], date_str, max_figs=1)

    if len(figs) >= 3:
        main_fig, block1_fig, block2_fig = figs[0][0], figs[1][0], figs[2][0]
        fig_instructions = f"""
첨부된 논문 PDF에서 추출한 실제 Figure 이미지 경로 (아래 정확한 경로만 사용하세요):
- 전체 Figure 1: `{main_fig}`
- 블록 ① 확대 이미지: `{block1_fig}`
- 블록 ② 확대 이미지: `{block2_fig}`
- **전체 Figure → 블록별 확대 Figure 단계적 해설**: 먼저 전체 Figure(`{main_fig}`)를 도입부 아래에 보여준 뒤, `{block1_fig}`과 `{block2_fig}`를 각각 `## 블록 ①`, `## 블록 ②` 소제목 아래에 배치해 그림 속 화살표와 블록이 무슨 뜻인지 친절하게 짚어주세요.
"""
        structure_instructions = f"""- **구성**:
  1. 도입 문단: 쉬운 비유로 시작하는 문제 제기 + 논문 원제목·공개일·arXiv 링크(`{paper['link']}`) + 전체 Figure(`![직관적인 한국어 캡션]({main_fig})`) 삽입
  2. `## 블록 ① 핵심 컨셉`: `![블록 1 한국어 캡션]({block1_fig})`를 삽입하고 기존 방식의 병목과 이 논문이 제안한 Method의 핵심 아이디어를 그림의 흐름(`입력 → 핵심 모듈 → 출력`)을 따라 쉽게 해설
  3. `## 블록 ② 세부 구조 및 실험 결과`: `![블록 2 한국어 캡션]({block2_fig})`를 삽입하고 확인된 정량 수치/결과와 함께, 아직 검증되지 않은 한계(Caveat)를 명확히 구분해 서술
  4. `## 내 로봇 시스템에 적용할 포인트`: 실제 로봇·AI 시스템 설계 시 참고할 실무 포인트 2~3개 불릿."""
    elif len(figs) >= 1:
        main_fig = figs[0][0]
        fig_instructions = f"""
첨부된 논문 PDF에서 추출한 실제 Figure 이미지 경로 (아래 정확한 경로만 사용하고, 다른 이미지 파일명은 절대 지어내지 마세요):
- 전체 Figure 1: `{main_fig}`
"""
        structure_instructions = f"""- **구성**:
  1. 도입 문단: 쉬운 비유로 시작하는 문제 제기 + 논문 원제목·공개일·arXiv 링크(`{paper['link']}`) + 전체 Figure(`![직관적인 한국어 캡션]({main_fig})`) 삽입
  2. `## 핵심 컨셉과 구조`: 기존 방식의 병목과 이 논문이 제안한 Method의 핵심 아이디어를 `입력 → 핵심 모듈 → 출력` 흐름으로 쉽게 해설 (추가 이미지는 넣지 마세요)
  3. `## 실험 결과 및 검증되지 않은 한계(Caveat)`: 확인된 정량 수치/결과와 함께, 아직 검증되지 않은 한계(Caveat)를 명확히 구분해 서술
  4. `## 내 로봇 시스템에 적용할 포인트`: 실제 로봇·AI 시스템 설계 시 참고할 실무 포인트 2~3개 불릿."""
    else:
        fig_instructions = """
(참고: 이번 논문 PDF에서는 그림을 추출하지 못했습니다. 마크다운 이미지 `![...](...)`를 절대 넣지 말고, 존재하지 않는 `fig1.png` 등의 그림을 언급하거나 묘사하지 마세요.)
"""
        structure_instructions = f"""- **구성**:
  1. 도입 문단: 쉬운 비유로 시작하는 문제 제기 + 논문 원제목·공개일·arXiv 링크(`{paper['link']}`)
  2. `## 핵심 컨셉과 Method 흐름`: 기존 방식의 병목과 이 논문이 제안한 Method의 핵심 아이디어를 `입력 → 핵심 모듈 → 출력` 단계로 명확히 해설
  3. `## 실험 결과 및 검증되지 않은 한계(Caveat)`: 확인된 정량 수치/결과와 함께, 아직 검증되지 않은 한계(Caveat)를 명확히 구분해 서술
  4. `## 내 로봇 시스템에 적용할 포인트`: 실제 로봇·AI 시스템 설계 시 참고할 실무 포인트 2~3개 불릿."""

    prompt = f"""당신은 피지컬 AI(Physical AI), 로봇 매니퓰레이션, 3D Vision, World Model 분야를 연구하는 엔지니어를 위한 리서치 피드 에디터입니다.

아래 선정된 arXiv 논문 1편에 대해 Jekyll `_research_feed` 포스트 마크다운 전체를 작성하세요.
독자가 **논문이 주장하는 Method의 핵심 컨셉을 빠르고 직관적으로 이해**할 수 있게 쓰는 것이 최우선 목표입니다.

출력 형식 (반드시 아래 YAML frontmatter로 시작하고, 코드블록(```)으로 감싸지 마세요):
---
layout: feed_note
title: "논문의 핵심 메커니즘이나 수치가 드러나는 구체적인 한국어 제목"
date: {date_header}
channel: research-papers
channel_label: "Research Papers"
tags: ["Manipulation", "VLA / VLM"]
summary: "2~3문장 핵심 요약 (공개일, 핵심 방법, 검증 범위 및 한계 포함)"
---
(참고: `tags`는 반드시 `["Manipulation", "VLA / VLM", "World Model", "3D Vision", "Humanoid & Locomotion", "Sim & Systems"]` 중에서 가장 알맞은 1~2개만 골라 배열로 작성하세요.)
{fig_instructions}
작성 원칙 (매우 중요):
- **고등학생도 단번에 이해하는 직관적 설명**: 전문 용어를 나열하기 전에 일상적인 쉬운 비유로 핵심 문제를 먼저 짚어주고, 수식이나 모듈이 '왜 필요한지' 직관적으로 풀어쓰세요.
- **수식 및 마크다운 가독성 규칙 (필수)**:
  - LaTeX 수식이 꼭 필요할 때는 인라인이라도 반드시 Kramdown 안전 문법인 `$$...$$`로 감싸세요 (예: `$$\\pi_{{0.5}}$$`, `$$q_t$$`). 단일 달러 기호(`$...$`)는 절대 사용하지 마세요.
  - 간단한 모델명·수치는 수식 대신 일반 텍스트나 유니코드(`π0.5`, `±20%`)로 자연스럽게 쓰세요.
  - 볼드(`**...**`)는 문단당 핵심 표현 1~2개 이내로 절제해 사용하세요.
  - 모든 본문 섹션 소제목은 반드시 `##` (H2) 레벨을 사용하세요.
  - 한 문단은 3~4문장 이내로 짧게 끊어 스캔하기 쉽게 작성하세요.
- **사실 엄수**: 논문 초록·본문·첨부 Figure에 없는 수치·실험 조건을 절대 지어내지 마세요.
{structure_instructions}

논문 메타데이터:
- Title: {paper['title']}
- Published: {paper['published']}
- Link: {paper['link']}
- Abstract: {paper['summary']}

PDF 도입부 발췌:
{pdf_text[:3500]}
"""

    contents: list = [prompt]
    for _, png_bytes in figs:
        contents.append(types.Part.from_bytes(data=png_bytes, mime_type="image/png"))

    text = call_gemini(contents, thinking_level="MEDIUM")
    if not text.startswith("---"):
        raise ValueError("Generated research-papers output missing YAML frontmatter.")
    # Inject source_url, pdf_url, and primary image into YAML frontmatter
    pdf_url = f"https://arxiv.org/pdf/{paper['arxiv_id']}.pdf" if paper.get("arxiv_id") else ""
    extra_fm = f'source_url: "{paper["link"]}"\n'
    if pdf_url:
        extra_fm += f'pdf_url: "{pdf_url}"\n'
    if figs:
        extra_fm += f'image: "{figs[0][0]}"\n'
    text = re.sub(r"^---\n", "---\n" + extra_fm, text, count=1)
    # Check body only (not frontmatter) to guarantee cropped figures are embedded
    parts = text.split("---", 2)
    body = parts[2] if len(parts) >= 3 else text
    for idx, (rel_path, _) in enumerate(figs, start=1):
        if rel_path not in body:
            img_md = f"\n![논문 주요 Figure {idx}]({rel_path})\n"
            m_h2 = re.search(r"(^## .+$)", body, flags=re.MULTILINE)
            if m_h2:
                pos = m_h2.end()
                body = body[:pos] + "\n" + img_md + body[pos:]
            else:
                body = body + "\n" + img_md
    if len(parts) >= 3:
        text = "---" + parts[1] + "---" + body
    else:
        text = body
    return text + "\n", paper["arxiv_id"]


def fetch_og_image(article_url: str, date_str: str) -> str:
    """Download og:image / twitter:image from a news article into images/research-feed/."""
    if not article_url:
        return ""
    try:
        html = http_get(article_url, timeout=20, retries=2).decode("utf-8", errors="ignore")
        m = re.search(
            r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]+content=["\']([^"\']+)["\']',
            html,
            flags=re.IGNORECASE,
        )
        if not m:
            m = re.search(
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\']',
                html,
                flags=re.IGNORECASE,
            )
        if not m:
            return ""
        img_url = urllib.parse.urljoin(article_url, m.group(1).strip())
        img_bytes = http_get(img_url, timeout=20, retries=2)
        if len(img_bytes) < 5000:
            return ""
        ext = ".jpg"
        lower_url = img_url.lower()
        if ".png" in lower_url:
            ext = ".png"
        elif ".webp" in lower_url:
            ext = ".webp"
        IMG_DIR.mkdir(parents=True, exist_ok=True)
        # Compress oversized hero images (>400KB) via PyMuPDF to keep Git repo fast and lightweight
        if fitz and len(img_bytes) > 400_000:
            try:
                pix = fitz.Pixmap(img_bytes)
                if pix.n - pix.alpha > 3:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                if pix.alpha:
                    pix = fitz.Pixmap(pix, 0)
                if pix.width > 1200:
                    scale = 1200 / pix.width
                    doc_tmp = fitz.open()
                    p_tmp = doc_tmp.new_page(width=pix.width * scale, height=pix.height * scale)
                    p_tmp.insert_image(p_tmp.rect, pixmap=pix)
                    pix = p_tmp.get_pixmap(alpha=False)
                    doc_tmp.close()
                img_bytes = pix.tobytes("jpeg", jpg_quality=82)
                ext = ".jpg"
            except Exception as comp_exc:
                print(f"Hero image compression skipped: {comp_exc}")
        fname = f"{date_str}-ai-robotics-hero{ext}"
        (IMG_DIR / fname).write_bytes(img_bytes)
        print(f"Saved article hero image: {IMG_DIR / fname} ({len(img_bytes)} bytes)")
        return f"/images/research-feed/{fname}"
    except Exception as exc:
        print(f"og:image fetch skipped ({article_url}): {exc}")
        return ""


def generate_ai_robotics_post(news_items: list[dict], date_str: str, date_header: str) -> tuple[str, str]:
    news_json = json.dumps(news_items[:15], ensure_ascii=False, indent=2)
    prompt = f"""당신은 피지컬 AI(Physical AI), 로보틱스, 멀티모달 AI 분야의 최신 동향을 정리하는 리서치 피드 에디터입니다.

아래 최신 로보틱스·AI 소식 목록에서 오늘({date_str}) 로보틱스·AI 연구자에게 가장 의미 있는 소식 1건을 선정해, Jekyll `_research_feed` 포스트 마크다운 전체를 작성하세요.
선정 우선순위:
1. 로봇 하드웨어/파운데이션 모델/시뮬레이션(Isaac, VLA, World Model, 휴머노이드, 매니퓰레이션) 발표
2. 오픈소스 모델·데이터셋·프레임워크 릴리스
3. 산업/연구기관의 실질적인 기술 진전 (단순 투자·인사·마케팅 기사 제외)

출력 형식 (반드시 아래 YAML frontmatter로 시작하고, 코드블록(```)으로 감싸지 마세요):
---
layout: feed_note
title: "핵심 변화나 구체적 포인트를 담은 한국어 제목"
date: {date_header}
channel: ai-robotics
channel_label: "AI & Robotics"
tags: ["Humanoid & Locomotion", "Sim & Systems"]
summary: "2~3문장 핵심 요약 (발표 주체·시점, 핵심 내용, 해석 시 주의할 한계 포함)"
---

(참고: `tags`는 반드시 `["Manipulation", "VLA / VLM", "World Model", "3D Vision", "Humanoid & Locomotion", "Sim & Systems"]` 중에서 가장 알맞은 1~2개만 골라 배열로 작성하세요.)

작성 원칙 (매우 중요):
- **사실 엄수**: 제공된 요약과 출처에 없는 수치나 세부 사항을 추측해서 쓰지 마세요. 발표 내용만으로 확인되지 않는 부분은 한계로 명확히 짚어주세요.
- **소제목 및 가독성 규칙**:
  - 글의 내용에 맞는 구체적이고 읽기 쉬운 소제목 3개를 반드시 `##` (H2) 레벨로 작성하세요.
  - 수식이 필요하면 단일 `$...$` 대신 `$$...$$`를 사용하고, 볼드(`**...**`)는 문단당 1~2개 이내로 절제하세요.
- **구성**:
  1. 도입 문단 (2~3문장): 왜 주목할 만한지 문제 제기 + 출처(기관/매체, 원문 링크) 명시
  2. `## 소제목 1`: 무엇이 달라졌는지 핵심 기술·구조 정리
  3. `## 소제목 2`: 발표에서 확인된 근거와 주의해서 읽어야 할 한계
  4. `## 소제목 3`: 로보틱스·AI 연구자/엔지니어 관점의 의미 (2~3개 불릿)

후보 소식 목록:
{news_json}
"""
    text = call_gemini(prompt, thinking_level="MEDIUM")
    if not text.startswith("---"):
        raise ValueError("Generated ai-robotics output missing YAML frontmatter.")
    # Extract first URL in output for dedup tracking and hero image
    m = re.search(r"https?://[^\s\)\"'>]+", text)
    used_url = m.group(0).rstrip(".,;:") if m else ""
    hero_path = fetch_og_image(used_url, date_str)
    extra_fm = ""
    if used_url:
        extra_fm += f'source_url: "{used_url}"\n'
    if hero_path:
        extra_fm += f'image: "{hero_path}"\n'
    if extra_fm:
        text = re.sub(r"^---\n", "---\n" + extra_fm, text, count=1)
    # Check body only (not frontmatter!) so hero_path is actually inserted into the article
    parts = text.split("---", 2)
    body = parts[2] if len(parts) >= 3 else text
    if hero_path and hero_path not in body:
        m_h2 = re.search(r"(^#{2,3} .+$)", body, flags=re.MULTILINE)
        img_md = f"\n![기사 대표 이미지]({hero_path})\n"
        if m_h2:
            pos = m_h2.start()
            body = body[:pos] + img_md + "\n" + body[pos:]
        else:
            body = body + "\n" + img_md
    if len(parts) >= 3:
        text = "---" + parts[1] + "---" + body
    else:
        text = body
    return text + "\n", used_url


_CURRENCY_RE = re.compile(r"^\d[\d,.]*(?:\s*[/–\-~]\s*|\s*[kKmMbBtT%]+|\s+(?:million|billion|thousand|달러|원|만|억|USD|KRW))$", re.I)
_MATH_TOKEN_RE = re.compile(r"[\\_^=<>+×→|{}()]")
_SIMPLE_VAR_RE = re.compile(r"^(?:-?\d+(?:\.\d+)?|[a-zA-Z]{1,3}(?:['*]|(?:\s*,\s*[a-zA-Z]{1,3})+)?)$")


def _convert_inline_math_in_segment(seg: str) -> str:
    """Convert single-dollar inline math $...$ to Kramdown-safe $$...$$ while preserving currency."""
    def repl(match: re.Match) -> str:
        inner = match.group(1)
        stripped = inner.strip()
        if not stripped:
            return match.group(0)
        # Keep currency ranges/amounts like $4/$20, $5–$10, $100K untouched
        if _CURRENCY_RE.match(stripped) or stripped.endswith(("/", "–", "-", "~")):
            return match.group(0)
        if re.match(r"^\d[\d,.]*\s*/[a-zA-Z]+$", stripped):
            return match.group(0)
        if _MATH_TOKEN_RE.search(stripped) or _SIMPLE_VAR_RE.match(stripped):
            return f"$${inner}$$"
        return match.group(0)

    return re.sub(
        r"(?<!\\)(?<!\$)\$(?!\$)(?!\s)([^$\n]+?)(?<!\s)(?<!\\)\$(?!\$)",
        repl,
        seg,
    )


def normalize_inline_math(body: str) -> str:
    """Convert inline $...$ math to Kramdown-safe $$...$$ outside code fences and inline code."""
    lines = body.splitlines(keepends=True)
    out: list[str] = []
    in_fence = False
    for line in lines:
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue
        # Split on inline code spans `...` so we never touch code
        pieces = re.split(r"(`[^`\n]+`)", line)
        for i in range(0, len(pieces), 2):
            pieces[i] = _convert_inline_math_in_segment(pieces[i])
        out.append("".join(pieces))
    return "".join(out)


def sanitize_post(md_text: str, repo_root: Path | None = None) -> str:
    """Sanitize YAML frontmatter AND markdown body (Kramdown-safe math, valid local images, heading level, fences)."""
    root = repo_root or Path(".")
    md_text = sanitize_frontmatter(md_text)
    parts = md_text.split("---", 2)
    if len(parts) < 3:
        return md_text
    fm, body = parts[1], parts[2]

    # 1. Normalize inline $...$ math -> $$...$$ for Kramdown + MathJax safety
    body = normalize_inline_math(body)

    # 2. Strip any hallucinated / missing local image markdown links
    def check_img(match: re.Match) -> str:
        path = match.group(2).strip()
        if path.startswith(("http://", "https://")):
            return match.group(0)
        target = root / path.lstrip("/")
        if target.exists() and target.is_file() and target.stat().st_size > 0:
            return match.group(0)
        print(f"Stripped missing image link from generated post: {path}")
        return ""

    body = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", check_img, body)

    # 3. Promote ### headings to ## if the article has no ## headings at all
    if not re.search(r"^## ", body, flags=re.MULTILINE) and len(re.findall(r"^### ", body, flags=re.MULTILINE)) >= 2:
        body = re.sub(r"^### ", "## ", body, flags=re.MULTILINE)

    # 4. Ensure blank line before opening fenced code blocks so Kramdown parses them cleanly
    body = re.sub(r"([^\n])\n(```[a-zA-Z0-9_-]*\n)", r"\1\n\n\2", body)

    # 5. Collapse excessive blank lines
    body = re.sub(r"\n{3,}", "\n\n", body)

    return "---" + fm + "---" + body


def sanitize_frontmatter(md_text: str) -> str:
    """Escape unescaped interior double quotes in title/summary YAML lines so Jekyll never fails to build."""
    parts = md_text.split("---", 2)
    if len(parts) < 3:
        return md_text
    fixed_lines = []
    for line in parts[1].splitlines():
        m = re.match(r'^(title|summary):\s*"(.*)"\s*$', line)
        if m:
            key, val = m.group(1), m.group(2)
            safe_val = val.replace('\\"', '"').replace('"', "'")
            fixed_lines.append(f'{key}: "{safe_val}"')
        else:
            fixed_lines.append(line)
    return "---\n" + "\n".join(fixed_lines).strip() + "\n---" + parts[2]


def run_for_date(date_str: str, force: bool, seen_refs: set[str]) -> list[str]:
    today_str = NOW_KST.strftime("%Y-%m-%d")
    if date_str == today_str:
        date_header = NOW_KST.strftime("%Y-%m-%d %H:%M:%S +0900")
    else:
        date_header = f"{date_str} 07:00:00 +0900"
    errors: list[str] = []

    papers_file = OUT_DIR / f"{date_str}-research-papers.md"
    if papers_file.exists() and not force:
        print(f"Already exists: {papers_file}")
    else:
        try:
            papers = fetch_arxiv_papers(seen_refs)
            if not papers:
                raise RuntimeError("No new papers fetched from arXiv.")
            content, used_aid = generate_research_paper_post(papers, date_str, date_header)
            papers_file.write_text(sanitize_post(content), encoding="utf-8")
            from validate_posts import validate_post
            val_errors = validate_post(papers_file, Path("."), is_feed=True)
            if val_errors:
                papers_file.unlink(missing_ok=True)
                raise ValueError("Validation failed (quarantined): " + "; ".join(val_errors))
            if used_aid:
                seen_refs.add(used_aid)
            print(f"Generated & validated: {papers_file}")
        except Exception as exc:
            msg = f"{date_str} research-papers failed: {exc}"
            print(msg)
            errors.append(msg)

    news_file = OUT_DIR / f"{date_str}-ai-robotics.md"
    if news_file.exists() and not force:
        print(f"Already exists: {news_file}")
    else:
        try:
            news_items = fetch_ai_robotics_news(seen_refs)
            if not news_items:
                raise RuntimeError("No new AI & Robotics items fetched from RSS feeds.")
            content, used_url = generate_ai_robotics_post(news_items, date_str, date_header)
            news_file.write_text(sanitize_post(content), encoding="utf-8")
            from validate_posts import validate_post
            val_errors = validate_post(news_file, Path("."), is_feed=True)
            if val_errors:
                news_file.unlink(missing_ok=True)
                raise ValueError("Validation failed (quarantined): " + "; ".join(val_errors))
            if used_url:
                seen_refs.add(used_url)
            print(f"Generated & validated: {news_file}")
        except Exception as exc:
            msg = f"{date_str} ai-robotics failed: {exc}"
            print(msg)
            errors.append(msg)

    return errors


def sync_with_remote_main() -> None:
    """In GitHub Actions, fast-forward to latest origin/main so queued runs never act on a stale SHA."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    try:
        subprocess.run(["git", "fetch", "origin", "main"], check=True, timeout=30)
        res = subprocess.run(
            ["git", "merge", "--ff-only", "origin/main"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if res.returncode == 0:
            out = (res.stdout or "").strip()
            if out:
                print(f"[sync] {out}")
        else:
            print(f"[sync] ff-only skipped: {(res.stderr or '').strip()}")
    except Exception as exc:
        print(f"[sync] Warning: could not sync origin/main before generation: {exc}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backfill-from", default=os.environ.get("BACKFILL_FROM", ""), help="Start date YYYY-MM-DD to backfill up to today")
    parser.add_argument("--force", action="store_true", help="Overwrite existing posts for target date(s)")
    args = parser.parse_args()

    sync_with_remote_main()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seen_refs = load_existing_references()

    today_str = NOW_KST.strftime("%Y-%m-%d")
    if args.backfill_from:
        start_dt = datetime.strptime(args.backfill_from, "%Y-%m-%d").date()
        end_dt = NOW_KST.date()
        dates = []
        cur = start_dt
        while cur <= end_dt:
            dates.append(cur.strftime("%Y-%m-%d"))
            cur += timedelta(days=1)
    else:
        dates = [today_str]

    all_errors: list[str] = []
    for idx, d in enumerate(dates):
        if idx > 0:
            time.sleep(12)
        all_errors.extend(run_for_date(d, args.force, seen_refs))

    if len(dates) == 1 and len(all_errors) == 2:
        raise RuntimeError("Both channels failed: " + " | ".join(all_errors))


if __name__ == "__main__":
    main()
