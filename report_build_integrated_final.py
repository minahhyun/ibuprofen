from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rdkit import Chem
from rdkit.Chem import Draw, rdMolDescriptors
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT
FIG = ROOT / "figures"
RESULTS = ROOT / "results" / "ibuprofen"
BONUS = RESULTS / "bonus"
OUT_MD = REPORT / "ibuprofen_integrated_final_20261221.md"
OUT_DOCX = REPORT / "ibuprofen_integrated_final_20261221.docx"
OUT_PDF = REPORT / "ibuprofen_integrated_final_20261221.pdf"
IBU = "CC(C)Cc1ccc(C(C)C(=O)O)cc1"
OLD_INPUT = json.loads((RESULTS / "input.json").read_text(encoding="utf-8-sig"))["smiles"]

for f in (FIG, REPORT):
    f.mkdir(parents=True, exist_ok=True)


def rdkit_mol(smiles: str):
    m = Chem.MolFromSmiles(smiles)
    if m is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    return m


def save_route_figure(path: Path):
    items = [
        ("Isobutylbenzene", "CC(C)Cc1ccccc1"),
        ("4-isobutylpropiophenone", "CCC(=O)c1ccc(CC(C)C)cc1"),
        ("Methyl ibuprofen ester", "COC(=O)C(C)c1ccc(CC(C)C)cc1"),
        ("Ibuprofen", IBU),
    ]
    fig, ax = plt.subplots(figsize=(15.5, 5.1))
    ax.set_xlim(0, 15.5); ax.set_ylim(0, 5.1); ax.axis("off")
    xs = [1.95, 5.85, 9.7, 13.55]
    for i, ((name, smi), x) in enumerate(zip(items, xs)):
        im = Draw.MolToImage(rdkit_mol(smi), size=(430, 250), kekulize=True)
        ax.imshow(im, extent=(x-1.65, x+1.65, 1.65, 3.62), zorder=2)
        ax.text(x, 4.35, name, ha="center", va="center", fontsize=12, fontweight="bold")
        ax.text(x, 1.2, f"Step {i}" if i else "Starting material", ha="center", fontsize=10, color="#344054")
        if i < 3:
            ax.annotate("", xy=(x+2.10, 2.58), xytext=(x+1.78, 2.58),
                        arrowprops=dict(arrowstyle="->", lw=2, color="#167d83"))
    labels = [
        (3.9, "Propionyl chloride\nAlCl₃ · 87 °C · ~1 min\n95% reported*"),
        (7.75, "Oxidative aryl migration\nICl / TMOF / DMF\n91% at 2.5 min"),
        (11.62, "Ester hydrolysis\nNaOH / H₂O / MeOH\nstep yield unconfirmed"),
    ]
    for x, txt in labels:
        ax.text(x, 0.65, txt, ha="center", va="center", fontsize=9.3, color="#243b53")
    ax.text(7.75, 4.88, "Snead–Jamison continuous-flow sequence (literature route)", ha="center", fontsize=15, fontweight="bold")
    ax.text(7.75, 0.08, "*95% is reported at the membrane-separator outlet in a secondary review; overall process yield reported separately: 83% sodium ibuprofen.", ha="center", fontsize=8.5)
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def save_route_tree(path: Path):
    fig, ax = plt.subplots(figsize=(14, 6.8))
    ax.set_xlim(0, 14); ax.set_ylim(0, 7); ax.axis("off")
    def box(x, y, w, h, title, body, color):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, edgecolor="#31566f", lw=1.4, zorder=2))
        ax.text(x+w/2, y+h*.68, title, ha="center", va="center", fontsize=10.5, fontweight="bold")
        ax.text(x+w/2, y+h*.31, body, ha="center", va="center", fontsize=8.7, wrap=True)
    box(.3, 2.8, 2.2, 1.15, "공통 출발물질", "Isobutylbenzene", "#e7f3f3")
    # route A
    ya=4.75
    labelsA=[("A1 · 아실화", "4-isobutylpropiophenone"),("A2 · aryl 이동", "Methyl ibuprofen ester"),("A3 · 가수분해", "Ibuprofen / sodium salt")]
    for i,(t,b) in enumerate(labelsA): box(3.2+i*3.45,ya,2.7,1.15,t,b,"#eaf2ff")
    # route B
    yb=.8
    labelsB=[("B1 · 아실화", "4-isobutylacetophenone"),("B2 · 수소화", "1-(4-isobutylphenyl)ethanol"),("B3 · 카보닐화", "Ibuprofen")]
    for i,(t,b) in enumerate(labelsB): box(3.2+i*3.45,yb,2.7,1.15,t,b,"#fff1df")
    ax.annotate("",xy=(3.15,5.3),xytext=(2.53,3.7),arrowprops=dict(arrowstyle="->",lw=1.8,color="#167d83"))
    ax.annotate("",xy=(3.15,1.35),xytext=(2.53,3.05),arrowprops=dict(arrowstyle="->",lw=1.8,color="#bf6b19"))
    for y in (5.3,1.35):
        for x in (5.92,9.37): ax.annotate("",xy=(x+.44,y),xytext=(x+.1,y),arrowprops=dict(arrowstyle="->",lw=1.8,color="#526777"))
    ax.text(7, 6.5, "문헌에 보고된 두 합성 경로의 가지 비교", ha="center", fontsize=15, fontweight="bold")
    ax.text(7, 6.05, "A: Snead–Jamison 연속흐름  |  B: BHC 특허 경로", ha="center", fontsize=10)
    ax.text(7, .1, "서로 다른 반응 설계의 비교도이며, AI가 실행한 경로나 동일 조건의 성능 비교가 아님.", ha="center", fontsize=9, color="#8b2f2f")
    fig.savefig(path,dpi=220,bbox_inches="tight",facecolor="white"); plt.close(fig)


def save_mopac_3d(path: Path):
    sdf = Chem.MolFromMolBlock((BONUS / "ibuprofen_3d.sdf").read_text(encoding="ascii"), removeHs=False)
    arc = (BONUS / "ibuprofen_pm7.arc").read_text(encoding="utf-8", errors="replace").splitlines()
    idx = next(i for i,x in enumerate(arc) if "FINAL GEOMETRY OBTAINED" in x)
    rows=[]
    for line in arc[idx+1:]:
        m=re.match(r"^\s*([A-Z][a-z]?)\s+(-?\d+(?:\.\d+)?(?:[Ee][+-]?\d+)?)\s+\+?1\s+(-?\d+(?:\.\d+)?(?:[Ee][+-]?\d+)?)\s+\+?1\s+(-?\d+(?:\.\d+)?(?:[Ee][+-]?\d+)?)",line)
        if m: rows.append((m.group(1),*(float(m.group(k)) for k in (2,3,4))))
        elif rows and len(rows)>=sdf.GetNumAtoms(): break
    if len(rows)<sdf.GetNumAtoms(): raise RuntimeError(f"Only {len(rows)} optimized coordinates")
    coords=np.array([r[1:] for r in rows[:sdf.GetNumAtoms()]])
    fig=plt.figure(figsize=(12,5.2))
    for k, elev, azim in [(1,35,145),(2,62,35)]:
        ax=fig.add_subplot(1,2,k,projection="3d")
        for bond in sdf.GetBonds():
            a,b=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
            ax.plot(coords[[a,b],0],coords[[a,b],1],coords[[a,b],2],color="#697586",lw=2,zorder=1)
        for i,atom in enumerate(sdf.GetAtoms()):
            element=atom.GetSymbol(); color={"C":"#3f4b5b","O":"#d83c45","H":"#e4e9ee"}.get(element,"#7257a5")
            size=55 if element=="C" else (75 if element=="O" else 16)
            ax.scatter(*coords[i],s=size,c=color,edgecolors="white",linewidths=.35,depthshade=True)
        ax.view_init(elev=elev,azim=azim); ax.set_axis_off(); ax.set_title(f"View {k}",fontsize=11)
        ranges=np.ptp(coords,axis=0); center=coords.mean(axis=0); span=max(ranges)*.62
        ax.set_xlim(center[0]-span,center[0]+span); ax.set_ylim(center[1]-span,center[1]+span); ax.set_zlim(center[2]-span,center[2]+span)
    fig.suptitle("Neutral ibuprofen · MOPAC PM7 optimized geometry",fontsize=14,fontweight="bold")
    fig.text(.5,.04,"Coordinates from ibuprofen_pm7.arc; bonds/topology from the matched 33-atom SDF. C gray · O red · H light gray.",ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.08,1,.92)); fig.savefig(path,dpi=220,bbox_inches="tight",facecolor="white"); plt.close(fig)


def save_charge_plot(path: Path):
    lines=(BONUS/"ibuprofen_pm7.out").read_text(encoding="utf-8",errors="replace").splitlines()
    start=next(i for i,x in enumerate(lines) if "ATOM NO." in x and "CHARGE" in x)
    values=[]
    for line in lines[start+1:]:
        m=re.match(r"\s*(\d+)\s+([A-Z][a-z]?)\s+(-?\d+\.\d+)",line)
        if not m:
            if values: break
            continue
        if m.group(2)!="H": values.append((int(m.group(1)),m.group(2),float(m.group(3))))
    x=np.arange(len(values)); colors=["#d83c45" if e=="O" else "#25838a" for _,e,_ in values]
    fig,ax=plt.subplots(figsize=(11.8,4.2)); ax.bar(x,[v for _,_,v in values],color=colors)
    ax.axhline(0,color="#344054",lw=.8); ax.set_xticks(x,[str(i) for i,_,_ in values]); ax.set_xlabel("MOPAC atom number (heavy atoms only)"); ax.set_ylabel("Net atomic charge (e)")
    ax.set_title("PM7 net atomic charges · ibuprofen C13H18O2",fontweight="bold"); ax.grid(axis="y",alpha=.2)
    fig.text(.5,.01,"O atoms 12 and 13: -0.5084 e and -0.5598 e. Population-analysis partial charges; not formal oxidation states.",ha="center",fontsize=8.7)
    fig.tight_layout(rect=(0,.08,1,1)); fig.savefig(path,dpi=220,bbox_inches="tight",facecolor="white"); plt.close(fig)


def save_step_montage(path: Path):
    paths=sorted(RESULTS.glob("ibu_ibu_*.png"),key=lambda p:p.name)
    cellw,cellh=460,330; cols=3; rows=(len(paths)+cols-1)//cols
    canvas=Image.new("RGB",(cols*cellw,rows*cellh),(255,255,255)); draw=ImageDraw.Draw(canvas)
    try: font=ImageFont.truetype("C:/Windows/Fonts/malgun.ttf",18)
    except Exception: font=ImageFont.load_default()
    for i,p in enumerate(paths):
        im=Image.open(p).convert("RGB"); im.thumbnail((430,275))
        x=(i%cols)*cellw; y=(i//cols)*cellh
        draw.text((x+10,y+5),p.name,fill=(25,40,55),font=font)
        canvas.paste(im,(x+(cellw-im.width)//2,y+35))
    canvas.save(path)


def make_figures():
    paths={
        "structure": FIG/"integrated_fig1_identity.png",
        "route": FIG/"integrated_fig2_literature_route.png",
        "tree": FIG/"integrated_fig3_route_tree.png",
        "mopac3d": FIG/"integrated_fig8_mopac_3d.png",
        "charges": FIG/"integrated_fig9_mopac_charges.png",
        "oldroute": FIG/"integrated_fig4_existing_ai_route.png",
        "conditions": FIG/"integrated_fig5_existing_conditions.png",
        "rawroute": FIG/"integrated_fig6_existing_route_overview.png",
        "steps": FIG/"integrated_fig7_existing_step_assets.png",
        "epi": BONUS/"episuite"/"official_beta_result_screen.png",
    }
    sources={"structure":FIG/"fig1_target_identity_check.png","oldroute":FIG/"fig1_route_ibuprofen_report.png","conditions":FIG/"fig2_conditions_ibuprofen_report.png","rawroute":RESULTS/"raw"/"ibuprofen_route_overview.png"}
    for key,src in sources.items():
        if not src.is_file() or Image.open(src).verify() is not None: pass
        Image.open(src).verify()
        Image.open(src).convert("RGB").save(paths[key])
    save_route_figure(paths["route"]); save_route_tree(paths["tree"]); save_mopac_3d(paths["mopac3d"]); save_charge_plot(paths["charges"]); save_step_montage(paths["steps"])
    if not paths["epi"].is_file(): raise FileNotFoundError(paths["epi"])
    return paths


FIGS=make_figures()

TITLE="이부프로펜 합성 경로·모델 분석 및 분자 물성 통합 보고서"
DATE="2026년 12월 21일"
SMILES=IBU
FORMULA="C13H18O2"
MW="206.28 g/mol"

sections=[]
def H(level,text): sections.append(("h",level,text))
def P(text): sections.append(("p",text))
def B(items): sections.append(("bullets",items))
def T(caption,headers,rows): sections.append(("table",caption,headers,rows))
def F(n,caption,description): sections.append(("figure",n,caption,description))

H(1,"요약")
P("이 보고서는 이부프로펜 합성 경로와 6개 계산 프로그램의 실제 실행 상태를 다시 대조하고, 새로 확보한 MOPAC PM7 및 EPA EPI Suite MPBPWIN 분석과 문헌 실험 수율을 별도 근거로 통합한다. 프로젝트 입력 파일은 이부프로펜이라는 이름과 달리 SMILES CC(C)Cc1ccccc1C(C)C(O)C(=O)O, C14H20O3, 236.31 g/mol에 해당한다. 기준 이부프로펜은 C13H18O2, 206.28 g/mol이다[1]. 따라서 기존 AI 경로·조건 결과는 표준 이부프로펜 예측으로 해석하지 않고 입력 불일치가 있는 실제 실행 결과로 보존한다.")
B(["AiZynthFinder: 잘못된 프로젝트 입력에 대해 258개 후보를 생성했으나 재고 기준 완결 경로는 0개.","SynthEx: offline_demo fixture 1개; 단계 미해결이며 조각 2개 모두 재고 밖.","ASKCOS: 원격 429, 로컬 서비스 연결 거부; 조건 결과 없음.","Parrot: 구조가 잘못된 메틸 에스터화 입력에서 top-15 조건 후보를 실제 생성했으나 프로젝트 경로와 연결되지 않음.","RXN Yield: 실제 추론 미실행. 보고 가능한 AI 수율 없음.","DRFP: 지문 생성 및 적용 범위 밖 체크포인트의 진단 추론은 실행했으나 수율 예측으로 채택 불가.","문헌 합성: Snead–Jamison 연속 흐름은 전체 83%를 직접 보고; 일부 단계값만 별도 문헌에 있음. BHC 특허 숫자는 전환율/선택도이며 단리 수율 아님.","MOPAC PM7: 올바른 C13H18O2 입력으로 실제 계산. EPI Suite MPBPWIN v1.44: 웹 베타에서 BP 및 MP 모델 예측을 실제 확보."])
P("기존 보고서가 말한 구조 입력 오류, 실행 실패, 모델 적용 한계는 유지하면서, 이번 통합본은 이전 문서에서 빠진 경로·조건 도식, 구조 자료, 문헌 경로 비교, MOPAC 및 EPI 결과를 추가한다. 각 출력의 실행 성공 여부와 화학적으로 적용 가능한지 여부를 분리해서 읽어야 한다.")

H(1,"연구 목적 및 범위")
P("목적은 합성 경로 탐색, 반응 조건 제안, 수율 추정 프로그램이 실제로 무엇을 출력했는지 재현 가능한 실행 로그와 원본 파일을 바탕으로 정리하고, 문헌 합성 경로 및 독립 물성 계산을 함께 제시하는 것이다. 이 보고서는 새 경로를 실험으로 검증하지 않았고, 실행되지 않은 기능을 성공으로 바꾸어 쓰지 않는다. 모델 출력은 실험 결과와 다르며, 잘못된 입력 구조로 얻은 출력은 기준 약물의 성능 근거가 아니다.")
P("비교 기준 구조는 PubChem CID 3672의 racemic ibuprofen이다. 기본 프로젝트 `input.json`을 수정하지 않았다. MOPAC와 EPI Suite 실행은 별도 bonus 디렉터리에서 올바른 구조로 수행했다[1].")

H(1,"이부프로펜의 화학적 특성과 구조")
P("이부프로펜의 화학명은 2-[4-(2-methylpropyl)phenyl]propanoic acid이며, 분자식은 C13H18O2, 분자량은 206.28 g/mol이다[1]. 구조는 para 치환된 phenyl 고리에 isobutyl기와 propionic acid 곁사슬을 가진다. 통상 약물은 racemate로 다루므로 비입체 SMILES `CC(C)Cc1ccc(C(C)C(=O)O)cc1`을 본 통합 계산 입력으로 썼다. 프로젝트에 저장된 잘못된 SMILES는 C14H20O3이고, 고리 치환 위치 및 추가 OH가 있어 표준 구조와 다르다.")
F(1,"기준 이부프로펜과 프로젝트 입력 구조 비교", "왼쪽은 기준 이부프로펜, 오른쪽은 프로젝트 파일에 이부프로펜으로 잘못 라벨된 구조다. 구조와 분자식이 다르므로 기존 AI 결과는 표준 이부프로펜 경로 예측으로 귀속할 수 없다.")
T("표 1. 보고서의 구조 입력과 결과 귀속 기준",["항목","기준 이부프로펜","기존 프로젝트 입력"],[["SMILES",IBU,OLD_INPUT],["분자식","C13H18O2","C14H20O3"],["분자량","206.28 g/mol","236.31 g/mol"],["보고서에서의 사용","문헌 비교, 새 MOPAC/EPI 계산","기존 6개 모델 실행 로그의 입력"]])

H(1,"문헌 합성 경로와 반응 단계")
P("기준 이부프로펜의 합성 경로는 AI 실행과 독립적으로 문헌에서 확인했다. Snead와 Jamison은 isobutylbenzene에서 시작해 Friedel–Crafts acylation, 산화적 1,2-aryl migration, ester hydrolysis를 연속 흐름으로 연결했다. 논문 초록 및 후속 문헌은 3분 공정과 전체 83% 수율(공정 보고에서는 sodium ibuprofen)을 기술한다[8,9]. 이 경로는 본 프로젝트의 AiZynthFinder가 만든 경로가 아니다.")
F(2,"Snead–Jamison 3단계 연속 흐름 경로", "문헌의 결합 형성과 중간체를 구조로 요약했다. 1단계 95%는 membrane separator 출구 기준이라는 리뷰의 조건부 보고이며, 2단계 91%는 ICl neat, 2.5분 체류 조건이다. 3단계 개별 수율은 확인하지 못했다. 전체 83%는 논문 직접 보고값이다[8,9].")
P("비교 가능한 별도 공업 경로로 BHC 특허는 isobutylbenzene의 acylation으로 4-isobutylacetophenone을 만들고, 이를 수소화하여 1-(4-isobutylphenyl)ethanol로 전환한 뒤 Pd 촉매 carbonylation으로 ibuprofen을 얻는 절차를 설명한다[10]. 특허 예의 GC/GLC 전환율과 선택도를 단리 수율로 간주하지 않았다.")
F(3,"독립 문헌 경로의 가지 비교도", "위 가지는 Snead–Jamison 연속 흐름, 아래 가지는 BHC 특허 경로를 단계 블록으로 나눴다. 두 경로는 문헌 기반 비교이며 모델 간 실험 대조나 권장 경로 순위가 아니다[8–10].")
T("표 2. 문헌 합성 단계와 확인된 실험 지표",["경로/단계","변환","조건 요약","문헌에서 확인된 값","값의 종류·주의"],[["Snead–Jamison 1","Isobutylbenzene + propionyl chloride → 4-isobutylpropiophenone","AlCl3, 87°C, 약 1 min","95%","막 분리기 출구 수율, 2차 리뷰 보고[9]"],["Snead–Jamison 2","Aryl ketone → methyl ibuprofen ester","ICl neat, 2.5 min","91%","실험 단계값; 1 min 조건의 개별값은 미확인[8]"],["Snead–Jamison 3","Methyl ester → ibuprofen/sodium ibuprofen","NaOH/H2O/MeOH, 약 90°C","미확인","개별 단계 수율 확인 못함"],["Snead–Jamison 전체","Isobutylbenzene → 최종 ibuprofen 관련 산물","3단계 연속 흐름, 총 약 3 min","83%","직접 보고 전체값; 단계값 곱으로 재계산하지 않음[8,9]"],["BHC 특허 예 1","Isobutylbenzene → IBAP","HF, 80°C, 3 h","전환율 85%; 선택도 81%","단리 수율로 보고되지 않음[10]"],["BHC 특허 예 2","IBAP → IBPE","Pd/C, H2, MeOH, 30°C","전환율 99.5%; 선택도 96.6%","단리 수율로 보고되지 않음[10]"],["BHC 특허 예 6","IBPE → ibuprofen","Pd/phosphine, CO/H2O, 산성 매질","전환율 99%; 선택도 69%","단리 수율로 보고되지 않음[10]"]])

H(1,"6개 프로그램의 분석 원리와 역할")
P("프로그램의 역할은 서로 다르므로 한 숫자로 순위를 매길 수 없다. AiZynthFinder와 SynthEx는 역합성/경로 탐색, ASKCOS와 Parrot은 반응 조건, RXN Yield는 반응 수율, DRFP는 반응 지문 표현(및 별도 학습된 회귀기의 입력 특징)을 주로 다룬다. 파일 존재 여부만으로 실행을 주장하지 않고 실행 로그, 입력, 출력 파일 및 적용성 검토를 함께 사용했다[2–7].")
T("표 3. 6개 프로그램의 목적과 실제 실행 상태",["프로그램","목적","실제 기록","해석/적용성"],[["AiZynthFinder","역합성 후보 트리 탐색","완료, 258 routes, 0 solved, 10.84 s","입력 구조가 기준 약물과 다르고 완료 경로가 없음[2]"],["SynthEx","전략/경로 생성 및 critic 평가","offline_demo 1 fixture, 1 route/step, solved=false","데모 fixture; 실서비스 합성 경로 검증 아님[3]"],["ASKCOS v2","반응 조건 추천 및 합성 계획","원격 HTTP 429; localhost:9100 health connection refused","조건 결과 파일 없음[4]"],["Parrot","반응 조건 top-k 추천","별도 잘못된 구조 반응에서 top-15 생성","실행 성공은 맞지만 대상 경로와 불일치, 조건 채택 불가[5]"],["RXN Yield","반응 수율 회귀 예측","not_run; ibuprofen output 없음","적용 범위 확인 불가; 수율값 없음[6]"],["DRFP","반응 fingerprint; 별도 모델의 입력 특징","2048-bit fingerprint 실행; B–H JSON 회귀 체크포인트 진단치 55.8412","Buchwald–Hartwig 전용 모델의 도메인 밖 출력, 수율로 부적합[7]"]])
P("각 실행 상태는 raw program_run_status.json 및 program_status.json에서 결과 파일의 presence와 별도로 확인했다. ASKCOS의 원격/local 로그는 askcos_local_run_status.json에, Parrot/SynthEx/AiZynthFinder/DRFP native output은 각 원본 파일에 보존돼 있다[13].")

H(1,"프로그램별 실제 실행 결과")
H(2,"AiZynthFinder")
P("실행 로그에는 10.84초, 100 iteration 제한, 258개 route, 688개 node가 기록되어 있다. 해결 route는 0개이고 `is_solved=false`다. top score 0.718460은 정책의 순위 점수이지 확률이나 수율이 아니다. 한 요약의 precursor 4종 중 3종이 ZINC 재고로 표시됐고, 1종은 재고 밖이다. route 단계의 분류는 `0.0 Unrecognized`로 기록됐다. 또한 target SMILES가 기준 이부프로펜과 다르다. 따라서 단계 설명 또는 상업적으로 실행 가능한 합성법으로 채택하지 않았다.")
H(2,"SynthEx")
P("실행 기록은 `offline_demo`, route 1개, 단계 1개다. `synthex_raw.json`에 나온 분해 조각은 `solved=false`, 두 조각 모두 `in_stock=false`다. Critic의 `acceptable` 표시는 fixture 내 평가 결과일 뿐, 완결 경로나 실제 모델의 이부프로펜 성능을 증명하지 않는다.")
H(2,"ASKCOS v2")
P("원격 실행은 API 429 Too Many Requests로 차단된 기록이 있고, 후속 localhost:9100 health check는 WinError 10061로 연결되지 않았다. 조건 결과 파일은 없다. 실패 화면은 최종 보고서에 넣지 않았으며, 날짜·상태·원인만 로그에서 서술했다.")
H(2,"Parrot")
P("Parrot은 실제로 top-15 조건 후보를 반환했다. 입력 반응은 `CC(C)Cc1ccccc1C(C)C(O)C(=O)O.CO>>CC(C)Cc1ccccc1C(C)C(O)C(=O)OC`로, 표준 이부프로펜이 아니라 잘못된 hydroxy/위치 구조의 methyl esterification이다. top-1 score −1.7179에서 sulfuric acid가 catalyst로 제안됐고 다음 후보에는 methanol 및 다른 reagent 조합이 나타난다. 이 score는 해당 Parrot 실행의 랭킹 점수이며 수율/확률이 아니다. 반응물·생성물 모두 검증된 문헌 합성 경로 단계와 동일하지 않으므로 조건 권고로 채택하지 않는다.")
T("표 4. Parrot top 후보 일부 (원본 top-15 중)",["rank","촉매","용매","시약","score","비고"],[["top-1","H2SO4","—","—","−1.7179","잘못된 프로젝트 입력의 methyl esterification"],["top-2","—","MeOH","H2SO4; sodium hydrogen carbonate","−2.0372","동일 입력 반응"],["top-3","—","MeOH","acetyl chloride","−2.3245","동일 입력 반응"]])
P("원본 15행 전체는 `results/ibuprofen/raw/parrot_raw.csv`에 보존되어 있다. collector 검증은 AiZynthFinder의 AZ-S1…AZ-S30 reaction IDs와 Parrot CSV의 반응키가 맞지 않는다고 보고했으며, 이는 Parrot 실행 자체가 없었다는 뜻은 아니지만 경로 단위로 결합할 수 없음을 확인한다[13].")
H(2,"RXN Yield")
P("실제 이부프로펜 route-step inference 파일이 없고 run status는 `not_run`이다. 로컬 inventory에는 Buchwald–Hartwig, Suzuki–Miyaura, USPTO 계열 checkpoint 후보가 기록돼 있지만, 문헌 경로의 Friedel–Crafts acylation, aryl migration, ester hydrolysis 및 Pd carbonylation에 대해 적용 가능성과 검증 성능을 확인하지 못했다. 입력 불일치까지 고려하면 수율 숫자를 보고할 근거가 없다[6].")
H(2,"DRFP")
P("DRFP 0.3.7에서 2048-bit fingerprint를 생성했고 현재 반응 문자열 기준 14개 bit가 켜졌다. 보유 XGBoost JSON checkpoint는 2048 feature, Buchwald–Hartwig 반응 전용으로 분류됐다. 진단 raw output 55.8412는 domain 밖 메틸 에스터화 입력에 대한 적용 불가 결과다. 이를 % yield로 읽거나 보고하지 않는다. 별도 DRFP fingerprint와 yield regressor는 다른 산출물이다. 과거 저장 지문은 4 set bits로 현 버전 재계산과 일치하지 않아 재현성도 미확정이다[7].")

H(1,"기존 그림·산출물 분석")
P("현재 report.docx에는 인라인 그림 1개, 표 0개가 있었다. 이전 report_20261221.pdf는 5페이지였고 Word로 읽었을 때 표 1개 및 인라인 그림 1개를 확인했다. 현재 report.docx는 7페이지다. 현재 Markdown의 본문은 길어졌지만 기존 경로/조건 그림을 본문에 넣지 않았고 Markdown 표는 DOCX에서 실제 표가 되지 않았다. 이 통합본은 기존 글의 구조·실행 결과를 보존하고 문헌 경로, Parrot top 결과, MOPAC/EPI 분석을 추가하면서 기존 시각자료도 위험 설명을 붙여 삽입한다.")
F(4,"기존 AiZynthFinder 경로 도식 (검증되지 않은 프로젝트 출력)", "기존 그림을 보존해 삽입했다. 표시된 단계 구조에는 프로젝트 입력의 추가 OH/치환 오류가 포함되어 있고, 실행 로그상 해결 경로가 0개이므로 완성 이부프로펜 합성 경로로 읽으면 안 된다.")
F(5,"기존 ASKCOS·Parrot 상태 요약 도식", "기존 report/figures 그림을 삽입했다. ASKCOS 요청 차단과 Parrot top-15 실행은 원시 상태 파일과 일치하지만, Parrot 입력 반응은 표준 이부프로펜 경로 단계가 아니다.")
F(6,"기존 원시 경로 개요 이미지", "results/ibuprofen/raw에 저장된 overview 그림을 보존했다. 실제 원본 파일을 열어 삽입했으며, target 구조 불일치 때문에 모델 출력 시각자료로만 취급한다.")
F(7,"기존 단계별 구조/반응 이미지 자산", "결과 폴더의 ibu_ibu_* 단계 이미지 10개를 contact sheet로 모았다. 파일명 순서가 완전한 반응 순서를 보장하지 않고 입력 구조가 틀렸으므로, 실험 절차나 올바른 이부프로펜 중간체로 해석하지 않는다.")
P("이부프로펜이 아닌 propranolol 자료 폴더에 `fig3_orthogonal_tree.png/svg`가 있지만, 다른 화합물 그림을 이부프로펜 경로로 재사용하지 않았다. 대신 그림 3에 이부프로펜 문헌에서 확인된 두 경로를 새로 비교했다. 이 구분으로 과거 자료를 적극적으로 보존하면서 화합물 혼동을 피했다.")

H(1,"문헌 수득률과 AI 예측값 구분")
P("표 2의 95%, 91%, 전체 83%는 문헌에 보고된 실험/공정 결과이며, 각각 측정 위치와 화학종 정의를 함께 적었다. 단계 3 개별 수율은 확인되지 않아 추정하거나 앞 단계와 곱하지 않았다. BHC 특허의 85%, 99.5%, 99%는 각각 conversion이며 선택도 81%, 96.6%, 69%와 함께 보고되었다. 이것을 isolated yield로 바꾸거나 누적 수율을 계산하지 않는다[8–10].")
P("AI 측면에서는 RXN Yield 출력이 없고 DRFP 출력은 domain 밖 진단값이다. 따라서 문헌 83%와 AI 예측을 같은 열에서 맞대거나, AI 예측 수율이 문헌 수율과 일치한다고 말하지 않는다. 유효한 모델 간 오차/MAE/R² 비교 자료도 현재 없다. 인용한 단계별 문헌값과 근거 구분은 별도 yield evidence 기록에도 보존돼 있다[15].")

H(1,"추가 물성 분석")
H(2,"MOPAC PM7 양자화학 계산")
P("별도 bonus 계산은 표준 비입체 ibuprofen SMILES `CC(C)Cc1ccc(C(C)C(=O)O)cc1`을 사용했다. RDKit ETKDG conformer와 MMFF 초기 완화를 만들고, MOPAC v23.2.5에서 `PM7 PRECISE OPT GEO-OK`로 좌표 최적화를 했다. 원본 output formula는 C13H18O2, 33 atoms, MW 206.2840이며 정상 종료와 약 1.99초의 wall-clock time을 기록했다. 계산 산출물은 `.mop`, `.out`, `.arc`, SDF와 별도 manifest에 남겼다[11,14].")
T("표 5. MOPAC PM7 실제 출력 요약",["계산값","결과","단위/해석"],[["Heat of formation","−104.24188","kcal/mol; PM7 모델 생성열"],["HOMO / LUMO","−9.395 / +0.096","eV"],["HOMO–LUMO gap","9.491","eV (두 값의 차)"],["Ionization potential","9.394673","eV"],["Dipole","2.31263 (≈2.313)","Debye"],["O atom 12 / 13 net charge","−0.508362 / −0.559849","e; partial atomic charges"]])
F(8,"MOPAC 최적화 이부프로펜 3차원 구조", "MOPAC .arc의 최종 최적화 좌표와 같은 순서의 33-atom SDF 결합 정보를 사용한 두 시점의 ball-and-stick 렌더링이다. 이것은 계산 기하구조이며 실험 구조 결정 결과가 아니다.")
F(9,"PM7 원자 순전하 분포", "MOPAC output의 heavy atom net charge를 그대로 도식화했다. 산소 두 원자의 음전하는 부분전하 결과이며 formal oxidation state가 아니다.")
P("생성열·궤도 에너지·부분전하는 기체상 반경험 계산 및 입력 conformer/최적화에 의존한다. 실험 열화학 자료나 결합 세기를 뜻하지 않는다. 과거 placeholder였던 `mopac_molecule_summary.csv`와 `mopac_atom_charges.csv`는 고치지 않았으며, 새 계산 원본은 `results/ibuprofen/bonus/`에 분리 보존했다.")
H(2,"EPI Suite MPBPWIN 물성 추정")
P("EPA 공식 페이지는 다운로드형 4.11의 실행 문제를 알리고 웹 베타를 안내한다[12]. 2026-12-21에 EPI Suite BETA 1.0에 올바른 이부프로펜 SMILES를 입력했고 MPBPWIN v1.44 결과를 실제 저장했다. BP는 323.1121°C, MP selected는 94.2188°C다. 부가 출력은 Joback MP 132.6500°C, Gold/Ogle MP 75.0033°C이며, 모델 평균 103.8266°C와 선택값 94.2188°C가 함께 출력되는 점을 원본에 보존했다. 두 선택값은 실험값이 아닌 추정값이다. API 응답의 experimentalValues는 빈 목록이고 화면에도 experimental value가 없다고 표시된다.")
T("표 6. EPI Suite MPBPWIN 실제 예측값",["물성","선택 추정값","모델 출력 상세","실험값 상태"],[["BP","323.1121 °C","Adapted Stein–Brown / MPBPVP","웹 결과에 없음"],["MP","94.2188 °C","Joback 132.6500; Gold/Ogle 75.0033; mean 103.8266 °C","웹 결과에 없음"]])
F(10,"EPA EPI Suite 웹 베타의 이부프로펜 입력 및 MPBP 결과 화면", "실제 웹 베타 화면에서 구조, 분자식/분자량, selected MP 및 BP가 보인다. 화면에 표시된 값은 모델 예측이며 experimental column은 Not available이다[12].")

H(1,"프로그램 간 비교, 한계와 개선 방향")
P("경로 탐색 결과는 완결 경로를 제공하지 못했고, 조건 결과는 ASKCOS에서 생성되지 않았으며 Parrot 결과는 잘못된 입력 반응에만 해당한다. 수율 기능의 유효 결과도 없다. 여섯 프로그램은 서로 다른 작업을 수행하므로 ‘어느 모델이 가장 정확한가’라는 결론을 낼 데이터가 없다. 이 보고서에서 비교 가능한 것은 실행 상태, 적용 대상, 실제 출력 종류와 구조 적합성이다.")
B(["우선 입력 JSON의 target SMILES를 표준 이부프로펜 구조와 대조해 수정한 별도 입력 버전을 만든 뒤, 새 output directory에서 AiZynthFinder와 조건 모델을 다시 실행한다. 기존 입력/로그는 덮어쓰지 않는다.","Parrot에는 문헌 route의 각 단계와 정확히 일치하는 mapped reaction SMILES를 넣고, top-k score를 yield로 해석하지 않는다.","ASKCOS는 API quota/서비스 상태를 확인한 후 실제 결과가 있을 때만 조건표를 추가한다. 현재의 429 또는 connection failure 캡처는 보고서에 넣지 않는다.","RXN Yield는 문헌 단계가 checkpoint 학습·검증 범위에 포함되는지 먼저 확인한다. 검증되지 않은 회귀 결과는 제외한다.","DRFP fingerprint 계산과 별도 yield model을 구별하고, 과거 bit-vector 불일치가 해소되기 전에는 과거 값을 재현했다고 쓰지 않는다.","문헌 yield와 AI output은 별도 열·별도 단위/정의로 유지한다. patent conversion/selectivity를 isolated yield라고 표기하지 않는다.","추가 MOPAC/EPI 값을 인용할 때 모델 버전·입력 구조·원본 경로를 항상 같이 기록한다."])

H(1,"종합 결론")
P("이번 검토는 기존 보고서가 보존한 구조 불일치 및 6개 모델 실행 상태를 유지하면서, 실제 적용 가능한 올바른 이부프로펜 구조를 기준으로 MOPAC PM7과 EPI Suite MPBPWIN을 추가 실행해 양자 계산 및 BP/MP 추정치를 확보했다. 문헌은 연속 흐름의 83% 전체 공정 수율을 보고하지만 개별 단계 수율 전체를 제공하지 않으며, 별도 특허의 conversion/selectivity를 단리 수율로 대체할 수 없다. 기존 AI 경로와 Parrot 조건은 잘못된 구조 입력에 연결되므로 이부프로펜 합성법으로 채택할 수 없다. 결과적으로 완성된 문헌 경로 도식과 실제 계산 자료는 추가됐지만, AI의 실험 검증 수율이나 완결 예측 경로는 새로 확보된 것이 없다.")

H(1,"참고문헌 및 데이터 출처")
refs=[
"[1] PubChem. Ibuprofen, CID 3672. https://pubchem.ncbi.nlm.nih.gov/compound/3672",
"[2] MolecularAI. AiZynthFinder source and documentation. https://github.com/MolecularAI/aizynthfinder",
"[3] Schwallergroup. SynthEx repository. https://github.com/schwallergroup/synthex",
"[4] MIT MLPDS. ASKCOS v2 context recommender. https://gitlab.com/mlpds_mit/askcosv2/context_recommender",
"[5] Wang et al. Parrot reaction condition prediction repository. https://github.com/wangxr0526/Parrot",
"[6] IBM RXN. RXN Yield repository, datasets and model implementation. https://github.com/rxn4chemistry/rxn_yields",
"[7] Probst, D.; Reymond, J.-L. Reaction fingerprints (DRFP) repository. https://github.com/reymond-group/drfp",
"[8] Snead, D. R.; Jamison, T. F. A Three-Minute Synthesis and Purification of Ibuprofen: Pushing the Limits of Continuous-Flow Processing. Angew. Chem. Int. Ed. 2015, 54, 983–987. https://doi.org/10.1002/anie.201409093",
"[9] Automating multistep flow synthesis: approach and challenges in integrating chemistry, machines and logic. Beilstein J. Org. Chem. 2017, 13, 960–987. https://www.beilstein-journals.org/bjoc/articles/13/97",
"[10] Elango et al. Method for producing ibuprofen. US Patent 4,981,995 A, 1991, Examples 1, 2, 6. https://patents.google.com/patent/US4981995A/en",
"[11] Stewart, J. J. P.; Moussa, J. E. MOPAC: An open-source semiempirical molecular orbital program. J. Open Source Softw. 2026, 11(119), 8025. https://doi.org/10.21105/joss.08025",
"[12] U.S. EPA. EPI Suite™ Estimation Program Interface; beta access and MPBPWIN description. https://www.epa.gov/tsca-screening-tools/epi-suitetm-estimation-program-interface ; web beta https://episuite.dev/EpiWebSuite/#/",
"[13] 프로젝트 native run/evidence: results/ibuprofen/raw/program_run_status.json, program_status.json, askcos_local_run_status.json, parrot_raw.csv, synthex_raw.json, aizynth_summary.json, drfp_yield_validation.json.",
"[14] 추가 계산 native evidence: results/ibuprofen/bonus/ibuprofen_pm7.mop, ibuprofen_pm7.out, ibuprofen_pm7.arc; results/ibuprofen/bonus/episuite/mpbpwin_response.json 및 run_record.json.",
"[15] 문헌 yield evidence: results/ibuprofen/bonus/yield/yield_review_ko.md, literature_yields.csv, yield_evidence.json."
]
for x in refs: P(x)

H(1,"기존·신규 보고서 및 그림 비교 기록")
P("읽기 전용 기준으로 확인한 이전 `report_20261221.pdf`는 5페이지, 표 1개, 인라인 이미지 1개(Word PDF import 기준)였다. 직전 `report.docx`는 7페이지, 표 0개, 인라인 그림 1개였고 Markdown의 열 표는 DOCX에서 실제 Word 표가 아니라 문단 텍스트로 풀려 있었다. 직전 문서는 구조 오류, AiZynthFinder 258/0, SynthEx demo, ASKCOS 실패, Parrot 분리 입력, RXN Yield 미실행, DRFP 적용 불가 및 placeholder MOPAC을 설명했다. 통합본은 위 사실을 유지하고 Parrot 실제 top-3, 문헌 두 경로와 yield definitions, MOPAC 실제 계산, EPI actual results, harness check status 및 그림 자산 inventory를 추가했다.")
P("복원·신규 그림: 기준/입력 구조 비교 1개; Snead–Jamison 문헌 경로 1개; 두 문헌 경로 비교 트리 1개; MOPAC 3D 구조와 원자전하 그림 2개; 기존 AiZynthFinder 경로·조건 요약·원시 경로 개요·단계 자산 contact sheet 4개; EPI 실제 화면 1개. 총 10개 figure callout을 Word 본문에 각각 삽입하도록 구성했다. 이전 propranolol 보고서의 orthogonal tree 파일은 화합물이 달라 이부프로펜 그림으로 재사용하지 않았다.")
P("기존 산출물 대조 목록: 직전 본문에는 구조 입력 불일치, AiZynthFinder의 258개 탐색/0개 해결, SynthEx offline demo, ASKCOS 원격 429 및 localhost 연결 실패, Parrot의 별도 변환 반응 top-15와 단계 연결 부재, RXN Yield 미실행, DRFP fingerprint smoke test 및 수율값으로 쓸 수 없다는 제한이 있었다. 이 항목은 본문 표와 해석에 유지했다. 직전 DOCX 본문에 있던 유일한 그림은 구조 확인 이미지였고, 직전 PDF에는 이미지 1개와 표 1개가 확인됐다. 프로젝트 자산 폴더에는 기존 AiZynthFinder 경로 그림, 조건 요약 그림, 원시 경로 개요, 단계 구조 PNG 10개가 있었으나 직전 보고서 본문에는 모두 빠져 있었다. 통합본에는 이 중 네 묶음을 각각 삽입했고 단계 PNG 10개는 한 contact sheet에 모았다. ibuprofen 이름을 붙인 특정 기존 합성 도식은 입력 분자 불일치를 표시한 뒤 참고용으로만 삽입했다. ibuprofen용 orthogonal tree 원본은 발견되지 않았으며, 검색된 기존 tree는 propranolol용이라 제외했다. 문헌 기반으로 새로 만든 두 경로 비교 트리를 대신 넣었다. 이전 본문의 기타 주제는 목적, 구조, 프로그램 실행 상태, 한계 및 결론 절에 남기고 구체 결과와 원본 경로를 보강했다.")
P("직전 원본 보고서에 기록된 출력 템플릿/Solar Pro 4 프롬프트 경로도 확인했다. 그러나 이 프로젝트 폴더에는 해당 모델 호출 로그가 없어 기존 또는 새 보고서를 Solar Pro 4가 직접 작성했다고 단정하지 않는다. 이 통합본은 원본 실행 파일과 인용문헌을 바탕으로 생성했다.")

def write_markdown():
    md=[f"# {TITLE}",f"\n{DATE}  \n대상: Ibuprofen · {FORMULA} · {MW}  \n기준 SMILES: `{SMILES}`\n","\n## 목차\n"]
    toc=["요약","연구 목적 및 범위","이부프로펜의 화학적 특성과 구조","문헌 합성 경로와 반응 단계","6개 프로그램의 분석 원리와 역할","프로그램별 실제 실행 결과","기존 그림·산출물 분석","문헌 수득률과 AI 예측값 구분","추가 물성 분석","프로그램 간 비교, 한계와 개선 방향","종합 결론","참고문헌 및 데이터 출처","기존·신규 보고서 및 그림 비교 기록"]
    md.extend([f"{i}. {x}" for i,x in enumerate(toc,1)])
    fig_paths={1:"figures/integrated_fig1_identity.png",2:"figures/integrated_fig2_literature_route.png",3:"figures/integrated_fig3_route_tree.png",4:"figures/integrated_fig4_existing_ai_route.png",5:"figures/integrated_fig5_existing_conditions.png",6:"figures/integrated_fig6_existing_route_overview.png",7:"figures/integrated_fig7_existing_step_assets.png",8:"figures/integrated_fig8_mopac_3d.png",9:"figures/integrated_fig9_mopac_charges.png",10:"../results/ibuprofen/bonus/episuite/official_beta_result_screen.png"}
    for s in sections:
        if s[0]=="h": md.append("\n"+"#"*(s[1]+1)+" "+s[2])
        elif s[0]=="p": md.append("\n"+s[1])
        elif s[0]=="bullets": md.extend("\n- "+x for x in s[1])
        elif s[0]=="figure": md.extend([f"\n![그림 {s[1]}. {s[2]}]({fig_paths[s[1]]})",f"\n그림 {s[1]}. {s[2]}. {s[3]}"])
        elif s[0]=="table":
            md.append("\n"+s[1]); md.append("|"+"|".join(s[2])+"|"); md.append("|"+"|".join(["---"]*len(s[2]))+"|")
            for row in s[3]: md.append("|"+"|".join(str(x).replace("|","/") for x in row)+"|")
    OUT_MD.write_text("\n".join(md)+"\n",encoding="utf-8")

def set_cell_shading(cell,fill):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement("w:shd"); shd.set(qn("w:fill"),fill); tcPr.append(shd)

def set_repeat_table_header(row):
    trPr=row._tr.get_or_add_trPr(); el=OxmlElement("w:tblHeader"); el.set(qn("w:val"),"true"); trPr.append(el)

def add_page_field(paragraph):
    r=paragraph.add_run(); begin=OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"),"begin")
    instr=OxmlElement("w:instrText"); instr.set(qn("xml:space"),"preserve"); instr.text=" PAGE "
    sep=OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"),"separate"); txt=OxmlElement("w:t"); txt.text="1"
    end=OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"),"end")
    r._r.extend([begin,instr,sep,txt,end])

def add_caption(doc,text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next=True
    r=p.add_run(text); r.bold=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor(58,76,91)

def add_table(doc,caption,headers,rows):
    add_caption(doc,caption)
    table=doc.add_table(rows=1,cols=len(headers)); table.style="Table Grid"; table.autofit=True
    set_repeat_table_header(table.rows[0])
    for i,h in enumerate(headers):
        c=table.rows[0].cells[i]; c.text=h; set_cell_shading(c,"D9EDEE"); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for p in c.paragraphs:
            for r in p.runs: r.bold=True; r.font.size=Pt(8)
    for ri,row in enumerate(rows):
        cells=table.add_row().cells
        for i,value in enumerate(row):
            cells[i].text=str(value); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ri%2: set_cell_shading(cells[i],"F4F7FA")
            for p in cells[i].paragraphs:
                p.paragraph_format.space_after=Pt(1); p.paragraph_format.line_spacing=1.0
                for r in p.runs: r.font.size=Pt(7.5)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)

def add_image(doc,n,caption,description):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True
    path=FIGS[{1:"structure",2:"route",3:"tree",4:"oldroute",5:"conditions",6:"rawroute",7:"steps",8:"mopac3d",9:"charges",10:"epi"}[n]]
    maxw=Cm(16.4); maxh=Cm(18 if n in (9,10) else 12)
    from PIL import Image as PILImage
    im=PILImage.open(path); ratio=im.height/im.width
    width=min(maxw,maxh/ratio)
    p.add_run().add_picture(str(path),width=width)
    add_caption(doc,f"그림 {n}. {caption}")
    d=doc.add_paragraph(description); d.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    for r in d.runs: r.font.size=Pt(8.5); r.font.color.rgb=RGBColor(83,96,109)

def add_toc(doc):
    p=doc.add_paragraph(); p.style="Heading 1"; p.add_run("목차")
    names=[s[2] for s in sections if s[0]=="h" and s[1]==1]
    for i,name in enumerate(names,1):
        p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(2)
        p.add_run(f"{i:02d}  {name}")

def write_docx():
    doc=Document(); sec=doc.sections[0]
    sec.page_width=Cm(21); sec.page_height=Cm(29.7); sec.left_margin=Cm(2.0); sec.right_margin=Cm(2.0); sec.top_margin=Cm(1.8); sec.bottom_margin=Cm(1.8)
    styles=doc.styles
    for sty in ("Normal","Title","Heading 1","Heading 2","Caption"):
        styles[sty].font.name="Malgun Gothic"; styles[sty]._element.rPr.rFonts.set(qn("w:eastAsia"),"Malgun Gothic")
    normal=styles["Normal"]; normal.font.size=Pt(9.5); normal.paragraph_format.space_after=Pt(5); normal.paragraph_format.line_spacing=1.13
    styles["Title"].font.size=Pt(23); styles["Title"].font.bold=True; styles["Title"].font.color.rgb=RGBColor(22,45,69)
    styles["Heading 1"].font.size=Pt(15); styles["Heading 1"].font.bold=True; styles["Heading 1"].font.color.rgb=RGBColor(0,105,110); styles["Heading 1"].paragraph_format.keep_with_next=True
    styles["Heading 2"].font.size=Pt(11); styles["Heading 2"].font.bold=True; styles["Heading 2"].font.color.rgb=RGBColor(27,58,84); styles["Heading 2"].paragraph_format.keep_with_next=True
    hdr=sec.header.paragraphs[0]; hdr.text="이부프로펜 합성·분자 분석 통합 보고서"; hdr.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    for r in hdr.runs: r.font.size=Pt(8); r.font.color.rgb=RGBColor(110,122,135)
    foot=sec.footer.paragraphs[0]; foot.alignment=WD_ALIGN_PARAGRAPH.CENTER; foot.add_run("별도 통합본 · "); add_page_field(foot)
    # Cover
    for _ in range(3): doc.add_paragraph()
    title=doc.add_paragraph(style="Title"); title.alignment=WD_ALIGN_PARAGRAPH.CENTER; title.add_run(TITLE)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run("기존 보고서 내용·그림 보존 검토 및 새 분석 통합").italic=True
    for _ in range(3): doc.add_paragraph()
    for line in [f"작성일: {DATE}","대상: Ibuprofen (racemate reference)",f"분자식: {FORMULA}    |    분자량: {MW}",f"기준 SMILES: {SMILES}","문서 상태: 기존 원본과 분리된 통합 수정본"]:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(line)
    doc.add_page_break(); add_toc(doc); doc.add_page_break()
    for s in sections:
        if s[0]=="h": doc.add_heading(s[2],level=s[1])
        elif s[0]=="p":
            p=doc.add_paragraph(s[1]); p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
        elif s[0]=="bullets":
            for x in s[1]:
                p=doc.add_paragraph(x,style="List Bullet"); p.paragraph_format.space_after=Pt(2)
        elif s[0]=="table": add_table(doc,*s[1:])
        elif s[0]=="figure": add_image(doc,*s[1:])
    doc.core_properties.title=TITLE; doc.core_properties.subject="Ibuprofen synthesis and model output review with MOPAC and EPI Suite integration"
    doc.core_properties.author="Integrated project report"
    doc.save(OUT_DOCX)

write_markdown(); write_docx()
print(json.dumps({"markdown":str(OUT_MD),"docx":str(OUT_DOCX),"figures":len(FIGS),"tables":sum(1 for x in sections if x[0]=='table'),"figure_numbers":[x[1] for x in sections if x[0]=='figure']},ensure_ascii=False,indent=2))

