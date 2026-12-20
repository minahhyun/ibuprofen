from __future__ import annotations

"""Rebuild the integrated final DOCX from the versioned template and figures."""

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPORT_DIR = PROJECT_ROOT
OUTPUT_DIR = REPORT_DIR
FIGURES_DIR = PROJECT_ROOT / "figures"
TEMPLATE = PROJECT_ROOT / "skill" / "synthesis-report" / "templates" / "final_report_template.docx"
DEPROTONATED_CPK = FIGURES_DIR / "deprotonated_cpk.png"
CONDITIONS_FIGURE = FIGURES_DIR / "final_fig3_conditions_readable.png"
OUTPUT_DOCX = OUTPUT_DIR / os.environ.get("IBUPROFEN_REPORT_OUTPUT_NAME", "ibuprofen_integrated_final_20261221.docx")


def build_conditions_figure(path: Path) -> None:
    """Redraw the historical ASKCOS/Parrot summary with separated labels."""
    plt.rcParams["font.family"] = "Malgun Gothic"
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(figsize=(12.2, 8.4), dpi=180)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 8.4)
    ax.axis("off")
    ax.text(6.1, 8.02, "기존 조건 요약 스키마 · 읽기 쉬운 재배치", ha="center", va="center",
            fontsize=18, fontweight="bold", color="#17324d")
    ax.text(6.1, 7.60, "과거 구조 불일치 입력에서 저장된 제안 · 실험 조건이나 검증된 경로가 아님",
            ha="center", va="center", fontsize=10, color="#596b7a")

    headers = [(0.35, "단계"), (1.65, "ASKCOS 1순위"), (6.95, "Parrot 1순위")]
    for x, label in headers:
        ax.text(x, 7.08, label, ha="left", va="center", fontsize=12, fontweight="bold", color="#087e83")

    rows = [
        ("1", "아세트산 무수물", "Et₃N", "130.00 °C", "아세트산 무수물", "Et₃N", "온도 예측 없음"),
        ("2", "NaBH₄", "—", "25.00 °C", "물 + NaBH₄", "—", "온도 예측 없음"),
        ("3", "황산", "—", "200.00 °C", "NMP + K+", "—", "온도 예측 없음"),
    ]
    y_positions = [5.92, 4.20, 2.48]
    for (stage, a_main, a_aux, a_temp, p_main, p_aux, p_temp), y in zip(rows, y_positions):
        ax.add_patch(plt.Rectangle((0.28, y - 0.68), 11.60, 1.38,
                                   facecolor="#f7f9fb", edgecolor="#cbd6df", lw=1.1))
        ax.text(0.78, y, stage, ha="center", va="center", fontsize=20,
                fontweight="bold", color="#17324d")
        ax.plot([1.35, 1.35], [y - 0.55, y + 0.55], color="#d7e0e7", lw=1)
        ax.plot([6.48, 6.48], [y - 0.55, y + 0.55], color="#d7e0e7", lw=1)
        ax.text(1.70, y + 0.28, a_main, ha="left", va="center", fontsize=14,
                fontweight="bold", color="#243b53")
        ax.text(1.70, y - 0.10, f"보조 시약/촉매: {a_aux}", ha="left", va="center", fontsize=10, color="#526575")
        ax.text(1.70, y - 0.42, f"기록 온도: {a_temp}", ha="left", va="center", fontsize=10, color="#526575")
        ax.text(6.83, y + 0.28, p_main, ha="left", va="center", fontsize=14,
                fontweight="bold", color="#243b53")
        ax.text(6.83, y - 0.10, f"보조 시약/촉매: {p_aux}", ha="left", va="center", fontsize=10, color="#526575")
        ax.text(6.83, y - 0.42, p_temp, ha="left", va="center", fontsize=10, color="#526575")
    ax.text(0.38, 1.12,
            "주의: 원본 도식은 잘못된 프로젝트 입력과 연결된 과거 출력이다. 물질·단계 대응과 실험 타당성은 검증되지 않았다.",
            ha="left", va="center", fontsize=9.5, color="#8b3434", wrap=True)
    fig.savefig(path, bbox_inches="tight", facecolor="white", dpi=220)
    plt.close(fig)


def remove_paragraph(paragraph: Paragraph) -> None:
    paragraph._element.getparent().remove(paragraph._element)


def add_picture_to_paragraph(paragraph: Paragraph, image: Path, width: Cm) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph._p.clear_content()
    paragraph.add_run().add_picture(str(image), width=width)


def set_text(paragraph: Paragraph, text: str) -> None:
    paragraph.clear()
    paragraph.add_run(text)


def add_before(reference, element) -> None:
    reference.addprevious(element)


def build_docx() -> None:
    for required in (TEMPLATE, DEPROTONATED_CPK):
        if not required.is_file():
            raise FileNotFoundError(f"Required relative project input is missing: {required.relative_to(PROJECT_ROOT)}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    build_conditions_figure(CONDITIONS_FIGURE)
    doc = Document(TEMPLATE)

    # Keep the student identifier in the first-page footer. This anchors it
    # at the bottom without pushing the cover content or page break forward.
    cover_mark = next((p for p in doc.paragraphs if p.text.strip().startswith("20251020")), None)
    section = doc.sections[0]
    section.different_first_page_header_footer = True
    section.footer_distance = Cm(1.05)
    if cover_mark is not None:
        mark_text = cover_mark.text
        remove_paragraph(cover_mark)
        p = section.first_page_footer.paragraphs[0]
        p.clear()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(mark_text)
        run.bold = True
        run.font.size = Pt(12)

    # Expand the existing contents list without changing its wording/order.
    toc_title = next((p for p in doc.paragraphs if p.text.strip() == "목차"), None)
    if toc_title is not None:
        toc_title.paragraph_format.space_after = Pt(14)
        for run in toc_title.runs:
            run.font.size = Pt(20)
            run.bold = True
        in_toc = False
        for p in doc.paragraphs:
            if p._p is toc_title._p:
                in_toc = True
                continue
            if in_toc and p._p.xpath('.//w:br[@w:type="page"]'):
                break
            if in_toc and p.text.strip():
                p.paragraph_format.space_after = Pt(20)
                p.paragraph_format.line_spacing = 1.5
                for run in p.runs:
                    run.font.size = Pt(18)

    # Replace the historical, overcrowded Figure 3 image with the readable redraw.
    caption3 = next((p for p in doc.paragraphs if p.text.strip().startswith("그림 3.")), None)
    if caption3 is not None:
        previous = caption3._p.getprevious()
        while previous is not None and not previous.xpath('.//w:drawing'):
            previous = previous.getprevious()
        if previous is None:
            raise RuntimeError("Could not find the image paragraph before Figure 3 caption")
        add_picture_to_paragraph(Paragraph(previous, caption3._parent), CONDITIONS_FIGURE, Cm(15.8))
        set_text(caption3, "그림 3. 기존 ASKCOS·Parrot 조건 제안 요약(읽기 쉽게 재배치)")
        next_p = caption3._p.getnext()
        if next_p is not None:
            desc = Paragraph(next_p, caption3._parent)
            if desc.text.strip():
                set_text(desc, "과거 구조 불일치 입력에서 저장된 1순위 출력이다. 단계 연결과 실험 타당성이 검증된 조건으로 해석하지 않는다.")

    # Replace the right panel of the CPK comparison with the supplied
    # deprotonated CPK capture; keep the original neutral CPK capture.
    if len(doc.tables) > 8:
        cpk_table = doc.tables[8]
        cell = cpk_table.cell(0, 1)
        image_p = cell.paragraphs[0]
        add_picture_to_paragraph(image_p, DEPROTONATED_CPK, Cm(7.4))
        for extra in cell.paragraphs[1:]:
            remove_paragraph(extra)
        label = cell.add_paragraph("Deprotonated · CPK · C13H17O2− · charge −1")
        label.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for p in doc.paragraphs:
        if p.text.startswith("그림 11."):
            set_text(p, "그림 11. 중성 및 탈양성자화 이부프로펜의 CPK 구조 비교")
        elif p.text.startswith("보유 화면에는 중성 CPK"):
            set_text(p, "중성 CPK와 탈양성자화 CPK 화면을 나란히 제시한다. 두 구조의 표면 형상을 정성적으로 볼 수 있지만, 동일한 렌더 설정·좌표·배율이 확인되지 않아 크기나 표면 차이를 정량 비교하지 않는다.")

    # Replace the former read-only harness snapshot with the preserved comparative run.
    harness_heading = next((p for p in doc.paragraphs if p.text.strip() == "기존 읽기 전용 설치 점검 기록"), None)
    if harness_heading is not None:
        set_text(harness_heading, "사전 점검 대비 보완 사항")
    old_harness_paras = [p for p in doc.paragraphs if p.text.strip().startswith(("근거: results/ibuprofen/bonus/harness_comparison/", "후속 1회 실행 보완 기록:"))]
    if old_harness_paras:
        set_text(old_harness_paras[0], "사전 점검 시점에는 설치·버전 확인만 담은 읽기 전용 run_status.json이 있었고, 호출 원본 로그나 동일 입력 실행 산출물이 없어 하네스 비교가 불가능했다. 이번에는 동일한 skill/synthesis-report/SKILL.md 사본의 SHA-256 일치를 확인하고 공통 prompt.txt를 사용했다. opencode와 codex 폴더에 각각 raw_log.txt, output.md, meta.json을 보존했다.")
    if len(old_harness_paras) > 1:
        set_text(old_harness_paras[1], "실행 결과는 다음 표와 같다. SHA-256 값과 각 CLI의 모델 선택·실행 상태는 results/ibuprofen/bonus/harness_comparison/*/meta.json 및 raw_log.txt에서 재현할 수 있다.")

    next_section = next((p for p in doc.paragraphs if p.text.strip().startswith("5. MOPAC")), None)
    if next_section is not None:
        sub = doc.add_paragraph("실제 동일 Skill·프롬프트 실행 결과", style="Heading 2")
        table = doc.add_table(rows=0, cols=3)
        table.style = "Table Grid"
        compare_rows = [
            ("항목", "OpenCode", "Codex"),
            ("CLI·실제 모델", "OpenCode v2.3.0 · Upstage solar-pro4", "Codex CLI v0.179.0 · 계정 기본 gpt-6-luna; 설정 solar-pro4는 ChatGPT 계정에서 지원되지 않음"),
            ("공통 입력", "공통 prompt.txt 및 SHA-256 일치 SKILL.md 사본", "공통 prompt.txt 및 SHA-256 일치 SKILL.md 사본"),
            ("산출물", "한국어 보고서 초안을 output.md에 생성", "상대경로 skill/synthesis-report/SOLAR_PRO4_PROMPT.md를 찾지 못해 실패 설명을 output.md에 기록; 초안 미생성"),
            ("보존 로그", "raw_log.txt 및 meta.json", "raw_log.txt 및 meta.json; raw_log에는 모델 실행 전 차단된 사전 시도도 포함"),
        ]
        for row_index, values in enumerate(compare_rows):
            cells = table.add_row().cells
            for cell, value in zip(cells, values):
                cell.text = value
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(8)
                        if row_index == 0:
                            run.bold = True
        limitation = doc.add_paragraph("Pi와 Feynman은 실행 명령을 확인하지 못해 미설치·실행 불가 사유만 기록했다 (results/ibuprofen/bonus/harness_comparison/availability.json). 동일 Skill SHA-256: 0c5d0042d4781b7367b04a90a7365e8f4511ef02944dd99851de0bafb2dac0b3; 공통 prompt.txt SHA-256: faf0d771170f8c6edfb1294481a8fecf2a72c2562f544d2c0ba5133161d761ce. 본 비교는 동일 Skill 재현 시 하네스별 경로 처리, 실행 안정성, 로그 보존 차이 분석이다. 두 하네스는 서로 다른 모델·프로바이더를 사용했고 Codex는 경로 문제로 초안을 생성하지 못했으므로 모델 성능이나 보고서 품질의 동등 비교로 해석하지 않는다.")
        next_section._p.addprevious(sub._p)
        next_section._p.addprevious(table._tbl)
        next_section._p.addprevious(limitation._p)

    # Preserve the source wording while removing machine-specific absolute paths.
    for p in doc.paragraphs:
        if "C:\\Users\\DS\\" in p.text:
            set_text(p, p.text.replace("C:\\Users\\DS\\", "<local path omitted>"))

    doc.core_properties.comments = "Rebuilt from skill/synthesis-report/templates/final_report_template.docx using relative project inputs."
    doc.save(OUTPUT_DOCX)
    print(f"Generated {OUTPUT_DOCX.relative_to(PROJECT_ROOT)}")
    print(f"Figure 3: {CONDITIONS_FIGURE.relative_to(PROJECT_ROOT)}")
    print(f"CPK input: {DEPROTONATED_CPK.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    build_docx()
