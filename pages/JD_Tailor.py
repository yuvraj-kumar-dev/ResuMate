import streamlit as st
import os, re, json, subprocess, tempfile, difflib
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

st.sidebar.markdown("""
<div style="text-align:center; padding: 10px 0;">
    <a href="https://github.com/yuvraj-kumar-dev/ResuMate" target="_blank"
       style="display:inline-flex;align-items:center;gap:.4rem;
              background:#13151f;border:1.5px solid #2a2d42;border-radius:8px;
              padding:.4rem .9rem;text-decoration:none;
              font-family:'DM Sans',sans-serif;font-size:.8rem;color:#a5b4fc;">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="#a5b4fc">
          <path d="M12 0C5.37 0 0 5.37 0 12c0 5.3 3.44 9.8 8.2 11.38.6.1.82-.26.82-.58v-2.03c-3.34.72-4.04-1.6-4.04-1.6-.54-1.38-1.33-1.75-1.33-1.75-1.09-.74.08-.73.08-.73 1.2.08 1.84 1.24 1.84 1.24 1.07 1.83 2.8 1.3 3.49 1 .1-.78.42-1.3.76-1.6-2.67-.3-5.47-1.33-5.47-5.93 0-1.31.47-2.38 1.24-3.22-.13-.3-.54-1.52.12-3.18 0 0 1.01-.32 3.3 1.23a11.5 11.5 0 0 1 3-.4c1.02 0 2.04.13 3 .4 2.28-1.55 3.29-1.23 3.29-1.23.66 1.66.25 2.88.12 3.18.77.84 1.24 1.91 1.24 3.22 0 4.61-2.81 5.63-5.48 5.92.43.37.81 1.1.81 2.22v3.29c0 .32.22.69.83.57C20.57 21.8 24 17.3 24 12c0-6.63-5.37-12-12-12z"/>
        </svg>
        ⭐ Star on GitHub
    </a>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown(
    '<div style="position: fixed; bottom: 0; width: 20vw; min-width: 200px; z-index: 100; '
    'text-align: center; padding-bottom: 10px; background: transparent;">'
    '<a href="https://www.producthunt.com/products/prompt-master?embed=true&utm_source=badge-featured'
    '&utm_medium=badge&utm_source=badge-resumate-5" target="_blank">'
    '<img src="https://api.producthunt.com/widgets/embed-image/v1/featured.svg?post_id=975004'
    '&theme=neutral&t=1749229261530" alt="ResuMate on Product Hunt" '
    'style="width: 250px; height: 54px; background: transparent;" /></a></div>',
    unsafe_allow_html=True,
)

hide_st_style = "<style>#MainMenu{visibility:hidden;}footer{visibility:hidden;}</style>"
st.markdown(hide_st_style, unsafe_allow_html=True)

# ─────────────────────────────────── auth ────────────────────────────────────
if "user" not in st.session_state:
    st.session_state.user = None
user = st.session_state.user

st.header("RESUMATE", divider=True)
st.subheader("🎯 Tailor Resume for a Job — in 30 Seconds")

if user:
    st.badge(f"Logged in as {user.email}")
    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()
else:
    st.badge(label="Guest Mode", icon=":material/person:")
    if st.button("Login"):
        st.switch_page("pages/Account.py")

# ─────────────────────────────────── CSS ─────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #0b0d14 !important;
    font-family: 'DM Sans', sans-serif;
}

.hero {
    background: linear-gradient(135deg, #1a1d2e 0%, #13151f 100%);
    border: 1.5px solid #2a2d42;
    border-radius: 16px;
    padding: 1.8rem 2rem;
    margin-bottom: 1.6rem;
    text-align: center;
}
.hero h2 { font-family:'Syne',sans-serif; font-size:1.5rem; color:#e2e8f0; margin:0 0 .4rem; }
.hero p  { color:#7c85a8; font-size:.9rem; margin:0; }

.step-row { display:flex; gap:.5rem; margin-bottom:1.4rem; flex-wrap:wrap; }
.step-pill {
    font-family:'Syne',sans-serif; font-size:.7rem; font-weight:600;
    letter-spacing:.06em; padding:.28rem .85rem; border-radius:50px;
    border:1.5px solid #2a2d42; color:#555d7a; background:#13151f;
}
.step-pill.active {
    background:linear-gradient(135deg,#6366f1,#8b5cf6);
    border-color:transparent; color:#fff; box-shadow:0 0 16px #6366f155;
}
.step-pill.done { border-color:#6366f166; color:#6366f1; }

.card {
    background:#13151f; border:1.5px solid #1e2130;
    border-radius:14px; padding:1.4rem 1.6rem; margin-bottom:1rem;
}

.diff-wrap { display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin:1rem 0; }
.diff-col  { background:#0d0f1a; border:1px solid #1e2130; border-radius:10px; padding:1rem; }
.diff-col h4 { font-family:'Syne',sans-serif; font-size:.8rem; letter-spacing:.06em; margin:0 0 .7rem; }
.diff-col.before h4 { color:#f87171; }
.diff-col.after  h4 { color:#4ade80; }
.diff-line { font-size:.78rem; line-height:1.6; padding:.15rem .3rem; border-radius:4px;
             font-family:'Courier New',monospace; white-space:pre-wrap; word-break:break-word; }
.diff-line.added   { background:#052e16; color:#86efac; }
.diff-line.removed { background:#2d0a0a; color:#fca5a5; text-decoration:line-through; }
.diff-line.same    { color:#4b5563; }

.change-card {
    background:#13151f; border-left:3px solid #6366f1;
    border-radius:0 8px 8px 0; padding:.6rem 1rem;
    margin-bottom:.5rem; font-size:.83rem; color:#c4caf5;
}

.score-wrap { text-align:center; padding:1.2rem; }
.score-num  { font-family:'Syne',sans-serif; font-size:3rem; font-weight:800;
              background:linear-gradient(135deg,#22c55e,#16a34a);
              -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.score-label { font-size:.8rem; color:#7c85a8; margin-top:.2rem; }

.kw-wrap { display:flex; flex-wrap:wrap; gap:.4rem; margin:.5rem 0; }
.kw-pill { font-size:.72rem; padding:.2rem .65rem; border-radius:50px; font-weight:600; }
.kw-hit  { background:#052e16; color:#4ade80; border:1px solid #166534; }
.kw-miss { background:#2d0a0a; color:#f87171; border:1px solid #7f1d1d; }

.timeline { border-left:2px solid #2a2d42; margin-left:.5rem; padding-left:1.2rem; }
.tl-item  { position:relative; margin-bottom:1rem; }
.tl-dot   { position:absolute; left:-1.55rem; top:.3rem; width:10px; height:10px;
             border-radius:50%; background:#6366f1; border:2px solid #0b0d14; }
.tl-title { font-family:'Syne',sans-serif; font-size:.8rem; font-weight:700; color:#a5b4fc; }
.tl-body  { font-size:.82rem; color:#7c85a8; margin-top:.15rem; }

.chat-wrap { display:flex; flex-direction:column; gap:.7rem; margin-bottom:1rem; }
.bubble {
    max-width:82%; padding:.75rem 1rem;
    border-radius:18px; font-size:.88rem; line-height:1.55;
}
.bubble.ai   { background:#1a1d2e; border:1px solid #252840;
               color:#c4caf5; border-bottom-left-radius:4px; align-self:flex-start; }
.bubble.user { background:linear-gradient(135deg,#4f46e5,#7c3aed);
               color:#fff; border-bottom-right-radius:4px; align-self:flex-end; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────── state ───────────────────────────────────
_JD_DEFAULTS = dict(
    jt_step=1,
    jt_jd_text="",
    jt_jd_url="",
    jt_job_info={},
    jt_original_payload={},
    jt_tailored_payload={},
    jt_latex="",
    jt_pdf=b"",
    jt_diff=[],
    jt_ats_score=0,
    jt_keywords_hit=[],
    jt_keywords_miss=[],
    # profile state (mirrors builder)
    jt_chat=[],
    jt_extracted_data={},
    jt_personal={},
    jt_experiences=[],
    jt_educations=[],
    jt_skills=[],
    jt_projects=[],
    jt_certs=[],
    jt_langs=[],
    jt_summary="",
    jt_target="",
)
for k, v in _JD_DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────── LLM ─────────────────────────────────────
def llm_call(prompt: str, model: str = "llama-3.3-70b-versatile") -> str:
    try:
        return ChatGroq(model=model).invoke(prompt).content
    except Exception:
        try:
            return ChatGroq(model="llama-3.1-8b-instant").invoke(prompt).content
        except Exception as e:
            return f"ERROR: {e}"

# ─────────────────────────────────── helpers ─────────────────────────────────
def _latex_escape(text: str) -> str:
    if not text:
        return ""
    chars = [
        ("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
        ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"),
        ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}"),
        ("<", r"\textless{}"), (">", r"\textgreater{}"),
    ]
    result = text
    for old, new in chars:
        result = result.replace(old, new)
    return result


def _sanitize_latex(latex: str) -> str:
    forbidden = ["fontspec","xunicode","xltxtra","unicode-math","mathspec","polyglossia"]
    clean = []
    for line in latex.splitlines():
        s = line.strip()
        if s.startswith(r"\usepackage") and any(p in s for p in forbidden):
            clean.append(f"% REMOVED: {line}")
        elif re.match(r"\\set(main|sans|mono)font", s):
            clean.append(f"% REMOVED: {line}")
        else:
            clean.append(line)
    return "\n".join(clean)


def _compile_via_api(latex: str) -> bytes | None:
    import requests as _req
    try:
        resp = _req.post(
            "https://latex.ytotech.com/builds/sync",
            json={"compiler": "pdflatex", "resources": [{"main": True, "content": latex}]},
            timeout=120,
        )
        if resp.status_code == 201 and resp.headers.get("Content-Type","").startswith("application/pdf"):
            return resp.content
        with st.expander("Cloud compile log"):
            try: st.code(resp.json().get("logs", resp.text[:2000]), language="text")
            except: st.code(resp.text[:2000])
        return None
    except Exception as e:
        st.warning(f"Cloud compiler unreachable: {e}"); return None


def _compile_local(latex: str) -> bytes | None:
    with tempfile.TemporaryDirectory() as tmpdir:
        tex = os.path.join(tmpdir, "resume.tex")
        pdf = os.path.join(tmpdir, "resume.pdf")
        with open(tex, "w", encoding="utf-8") as f:
            f.write(latex)
        for engine in ["pdflatex", "xelatex"]:
            ok = True
            for _ in range(2):
                try:
                    r = subprocess.run(
                        [engine, "-interaction=nonstopmode", "-halt-on-error",
                         f"-output-directory={tmpdir}", tex],
                        capture_output=True, text=True, timeout=90)
                    if r.returncode != 0: ok = False
                except (subprocess.TimeoutExpired, FileNotFoundError):
                    ok = False; break
            if ok and os.path.exists(pdf):
                with open(pdf,"rb") as f: return f.read()
            if os.path.exists(pdf): os.remove(pdf)
    return None


def _compile_latex(latex: str) -> bytes | None:
    latex = _sanitize_latex(latex)
    pdf   = _compile_via_api(latex)
    if pdf: return pdf
    return _compile_local(latex)


def _scrape_url(url: str) -> str:
    import requests as _req
    headers = {"User-Agent": "Mozilla/5.0 (compatible; ResuMate/1.0)"}
    try:
        r = _req.get(url, headers=headers, timeout=15)
        text = re.sub(r"<[^>]+>", " ", r.text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:8000]
    except Exception as e:
        return f"ERROR: {e}"


def _sync_extracted_data(data: dict):
    """Push extracted chat data into jt_ session state keys."""
    if data.get("personal"):
        st.session_state.jt_personal = data["personal"]
    if data.get("target_role"):
        st.session_state.jt_target = data["target_role"]
    if data.get("summary"):
        st.session_state.jt_summary = data["summary"]
    if data.get("experience"):
        st.session_state.jt_experiences = [
            {**e, "bullets": "\n".join(e["bullets"]) if isinstance(e.get("bullets"), list)
             else e.get("bullets", "")}
            for e in data["experience"]
        ]
    if data.get("education"):
        st.session_state.jt_educations = data["education"]
    if data.get("skills"):
        st.session_state.jt_skills = data["skills"]
    if data.get("projects"):
        st.session_state.jt_projects = data["projects"]
    if data.get("certifications"):
        st.session_state.jt_certs = data["certifications"]
    if data.get("languages"):
        st.session_state.jt_langs = data["languages"]


def _build_payload_from_state() -> dict:
    """Pull resume data — prefer builder state if available, else tailor state."""
    def pick(builder_key, tailor_key):
        bval = st.session_state.get(builder_key)
        tval = st.session_state.get(tailor_key)
        if bval: return bval
        return tval or ([] if isinstance(tval, list) else {})

    exps = pick("rb_experiences", "jt_experiences")
    return {
        "personal":    pick("rb_personal",    "jt_personal"),
        "summary":     st.session_state.get("rb_summary") or st.session_state.get("jt_summary",""),
        "experience": [
            {**e, "bullets": [b.strip() for b in e.get("bullets","").split("\n") if b.strip()]
                              if isinstance(e.get("bullets"), str) else e.get("bullets",[])}
            for e in exps
        ],
        "education":      pick("rb_educations", "jt_educations"),
        "skills":         pick("rb_skills",     "jt_skills"),
        "projects":       pick("rb_projects",   "jt_projects"),
        "certifications": pick("rb_certs",      "jt_certs"),
        "languages":      pick("rb_langs",      "jt_langs"),
    }

# ─────────────────────────────────── PROMPTS ─────────────────────────────────
JD_PARSE_PROMPT = """Extract key information from this job description and return ONLY valid JSON:
{{
  "job_title": "...",
  "company": "...",
  "required_skills": ["skill1", "skill2"],
  "preferred_skills": ["skill1"],
  "key_responsibilities": ["resp1", "resp2"],
  "experience_required": "e.g. 3-5 years",
  "keywords": ["keyword1", "keyword2"],
  "industry": "...",
  "seniority": "junior/mid/senior/lead"
}}

Job description:
{jd_text}
"""

EXTRACT_PROMPT = """You are a resume data extractor. Extract ALL information from the user input and return ONLY a valid JSON object (no markdown fences, no extra text) with this exact schema:

{{
  "target_role": "",
  "personal": {{
    "first_name": "", "last_name": "", "email": "", "phone": "",
    "location": "", "linkedin": "", "github": "", "website": ""
  }},
  "summary": "",
  "experience": [
    {{"title":"","company":"","location":"","duration":"","bullets":[]}}
  ],
  "education": [
    {{"degree":"","field":"","institution":"","duration":"","gpa":"","extras":""}}
  ],
  "skills": [{{"category":"","items":""}}],
  "projects":  [{{"name":"","tech":"","url":"","desc":""}}],
  "certifications": [{{"name":"","issuer":"","date":""}}],
  "languages": [{{"language":"","proficiency":""}}]
}}

Fill every field you can infer. Leave unknown fields as empty string or empty array.

User input:
\"\"\"
{user_input}
\"\"\"
"""

CHAT_SYSTEM = """You are ResuMate's friendly resume assistant. The user will paste career info in any format.
Ask brief follow-up questions to fill gaps (missing email, target role, education details, projects, etc.).
Keep replies short (2-4 sentences). End each reply with [READY] once you have enough info to build a resume."""

# ── MASTER TAILOR PROMPT — outputs the COMPLETE resume, not just diffs ──
TAILOR_PROMPT = """You are the world's best resume strategist and ATS optimization expert.

MISSION: Produce a COMPLETE, FULLY-TAILORED resume JSON for the candidate below.
Every single section must be present and optimized. Return ONLY valid JSON — no markdown fences, no commentary.

════════════════════════════════════
JOB INFO:
{job_info}

FULL JOB DESCRIPTION (read carefully — mirror its language):
{jd_text}

CANDIDATE RESUME (source of truth — do NOT invent new jobs/degrees):
{resume_json}
════════════════════════════════════

STRICT TAILORING RULES:

1. KEYWORD INJECTION
   - Every required_skill and keyword from the JD MUST appear naturally in the resume.
   - Mirror JD phrases verbatim where the candidate has matching experience.
   - Distribute keywords across summary, bullets, AND skills — not just one section.

2. BULLET REWRITING (every bullet must follow this formula)
   - Format: [Strong Action Verb] + [What you did] + [How/Tool] + [Quantified Result]
   - GOOD: "Engineered async LLM pipelines using LangChain and OpenAI, reducing latency by 45% for 15K+ daily users"
   - BAD:  "Worked on AI pipelines"
   - Every bullet MUST have a metric. Infer realistic ones from context if candidate didn't provide them.
   - Action verbs: Engineered / Architected / Spearheaded / Delivered / Automated / Reduced /
     Increased / Deployed / Designed / Migrated / Integrated / Led / Mentored / Optimized / Scaled / Built /
     Developed / Implemented / Launched / Collaborated / Streamlined

3. SUMMARY (3 sentences max)
   - Sentence 1: Years of experience + core identity + seniority match.
   - Sentence 2: 2-3 top technical strengths that directly match the JD.
   - Sentence 3: Unique value proposition mentioning the specific role/company if known.
   - Must contain at least 3 JD keywords.

4. SKILLS SECTION
   - Keep ALL existing skill categories from the candidate.
   - Add any required JD skills the candidate plausibly has based on their experience.
   - Enrich each category with closely related tools implied by their stack.
   - Remove skills completely irrelevant to this role.
   - Format: [{{"category": "Category Name", "items": "skill1, skill2, skill3"}}]

5. PROJECTS
   - Rewrite project descriptions to highlight aspects relevant to this JD.
   - Add tech stack mentions that appear in JD if candidate uses them.
   - Each project desc: 1-2 sentences with a metric.

6. EDUCATION — keep all entries exactly as provided, do not modify.

7. CERTIFICATIONS — keep all entries as provided.

8. SENIORITY TONE — match language to: {seniority}
   - junior: "assisted", "contributed", "supported", "helped build"
   - mid: "built", "developed", "implemented", "owned"
   - senior: "architected", "led", "spearheaded", "drove", "scaled"

9. COMPLETE OUTPUT — you MUST return ALL of these keys, even if some sections are empty arrays:
   personal, summary, experience (with full bullets arrays), education, skills, projects,
   certifications, languages, changes, ats_score, keywords_matched, keywords_missing

Return this EXACT JSON shape (fill ALL fields):
{{
  "personal": {{
    "first_name": "...", "last_name": "...", "email": "...", "phone": "...",
    "location": "...", "linkedin": "...", "github": "...", "website": "..."
  }},
  "summary": "...",
  "experience": [
    {{
      "title": "...",
      "company": "...",
      "location": "...",
      "duration": "...",
      "bullets": [
        "Full rewritten bullet 1 with metric",
        "Full rewritten bullet 2 with metric",
        "Full rewritten bullet 3 with metric",
        "Full rewritten bullet 4 with metric"
      ]
    }}
  ],
  "education": [
    {{"degree":"...","field":"...","institution":"...","duration":"...","gpa":"...","extras":"..."}}
  ],
  "skills": [
    {{"category": "...", "items": "skill1, skill2, skill3"}}
  ],
  "projects": [
    {{"name":"...","tech":"...","url":"...","desc":"..."}}
  ],
  "certifications": [
    {{"name":"...","issuer":"...","date":"..."}}
  ],
  "languages": [
    {{"language":"...","proficiency":"..."}}
  ],
  "changes": [
    {{"section": "Summary", "what": "...", "why": "...", "impact": "high"}},
    {{"section": "Experience", "what": "...", "why": "...", "impact": "high"}},
    {{"section": "Skills", "what": "...", "why": "...", "impact": "medium"}}
  ],
  "ats_score": 92,
  "keywords_matched": ["keyword1", "keyword2"],
  "keywords_missing": ["keyword3"]
}}
"""

# ─────────────────────────────────── BUILD LATEX ─────────────────────────────
def _build_latex(p: dict, style: str = "classic", color: str = "blue") -> str:
    esc          = _latex_escape
    personal     = p.get("personal", {})
    experience   = p.get("experience", [])
    education    = p.get("education", [])
    skills       = p.get("skills", [])
    projects     = p.get("projects", [])
    certs        = p.get("certifications", [])
    languages    = p.get("languages", [])
    summary      = p.get("summary", "").strip()
    achievements = p.get("achievements", [])

    def cventry(dur, title, org, loc, grade, bullets):
        bullets = [str(b) for b in (bullets or []) if str(b).strip()]
        if bullets:
            items = "\n    ".join(f"\\item {esc(b)}" for b in bullets)
            desc  = f"\\begin{{itemize}}\n    {items}\n\\end{{itemize}}"
        else:
            desc = ""
        return (f"\\cventry{{{esc(dur)}}}{{{esc(title)}}}{{{esc(org)}}}"
                f"{{{esc(loc)}}}{{{esc(grade)}}}{{{desc}}}\n")

    def cvitem(label, text):
        return f"\\cvitem{{{esc(label)}}}{{{esc(text)}}}\n"

    first = esc(personal.get("first_name",""))
    last  = esc(personal.get("last_name",""))
    email    = personal.get("email","")
    phone    = personal.get("phone","")
    loc      = esc(personal.get("location",""))
    linkedin = (personal.get("linkedin","").replace("https://","").replace("http://","")
                .replace("www.","").strip("/"))
    github   = (personal.get("github","").replace("https://","").replace("http://","")
                .replace("www.","").strip("/").replace("github.com/",""))
    website  = personal.get("website","")

    socials = ""
    if linkedin: socials += f"\\social[linkedin]{{{esc(linkedin.replace('linkedin.com/in/',''))}}}\n"
    if github:   socials += f"\\social[github]{{{esc(github)}}}\n"
    if website:  socials += f"\\homepage{{{esc(website)}}}\n"

    sections = ""
    if summary:
        sections += f"\n\\section{{Summary}}\n\\cvitem{{}}{{\\small {esc(summary)}}}\n"

    exp_entries = [e for e in experience if e.get("title","").strip() or e.get("company","").strip()]
    if exp_entries:
        sections += "\n\\section{Experience}\n"
        for e in exp_entries:
            bl = e.get("bullets",[])
            if isinstance(bl, str): bl = [b.strip() for b in bl.split("\n") if b.strip()]
            sections += cventry(e.get("duration",""), e.get("title",""),
                                e.get("company",""), e.get("location",""), "", bl)

    edu_entries = [e for e in education if e.get("institution","").strip() or e.get("degree","").strip()]
    if edu_entries:
        sections += "\n\\section{Education}\n"
        for e in edu_entries:
            parts = []
            if e.get("gpa"):    parts.append(f"GPA: {e['gpa']}")
            if e.get("extras"): parts.append(e["extras"])
            field = e.get("field","")
            deg   = f"{e.get('degree','')} in {field}" if field else e.get("degree","")
            sections += (f"\\cventry{{{esc(e.get('duration',''))}}}{{{esc(deg)}}}"
                         f"{{{esc(e.get('institution',''))}}}{{}}{{}}"
                         f"{{{esc('; '.join(parts)) if parts else ''}}}\n")

    sk_entries = [s for s in skills if s.get("category","").strip() and s.get("items")]
    if sk_entries:
        sections += "\n\\section{Technical Skills}\n"
        for s in sk_entries:
            items = s.get("items","")
            if isinstance(items, list):
                items = ", ".join(str(i) for i in items if str(i).strip())
            sections += cvitem(s["category"], items)

    pr_entries = [pr for pr in projects if pr.get("name","").strip()]
    if pr_entries:
        sections += "\n\\section{Projects}\n"
        for pr in pr_entries:
            parts = []
            if pr.get("tech"): parts.append(f"\\textit{{{esc(pr['tech'])}}}")
            if pr.get("desc"): parts.append(esc(pr["desc"]))
            if pr.get("url"):  parts.append(f"\\url{{{pr['url']}}}")
            sections += f"\\cvitem{{\\textbf{{{esc(pr['name'])}}}}}{{{' $\\cdot$ '.join(parts)}}}\n"

    ach_list = [str(a) for a in achievements if str(a).strip()]
    if not exp_entries and ach_list:
        sections += "\n\\section{Achievements \\& Activities}\n"
        for a in ach_list: sections += f"\\cvitem{{$\\bullet$}}{{{esc(a)}}}\n"

    cert_entries = [c for c in certs if c.get("name","").strip()]
    if cert_entries:
        sections += "\n\\section{Certifications}\n"
        for c in cert_entries:
            detail = ", ".join(x for x in [c.get("issuer",""), c.get("date","")] if x)
            sections += cvitem(c["name"], detail)

    lang_entries = [l for l in languages if l.get("language","").strip()]
    if lang_entries:
        sections += "\n\\section{Languages}\n"
        for l in lang_entries: sections += cvitem(l["language"], l.get("proficiency",""))

    doc  = f"\\documentclass[11pt,a4paper,{style}]{{moderncv}}\n"
    doc += f"\\moderncvstyle{{{style}}}\n\\moderncvcolor{{{color}}}\n"
    doc += "\\usepackage[T1]{fontenc}\n\\usepackage[utf8]{inputenc}\n"
    doc += "\\usepackage[scale=0.85]{geometry}\n\\usepackage{lmodern}\n\\usepackage{url}\n\n"
    doc += f"\\name{{{first}}}{{{last}}}\n"
    if phone: doc += f"\\phone[mobile]{{{esc(phone)}}}\n"
    if email: doc += f"\\email{{{esc(email)}}}\n"
    if loc:   doc += f"\\address{{{loc}}}{{}}{{}}\n"
    doc += socials
    doc += "\n\\begin{document}\n\\makecvtitle\n"
    doc += sections
    doc += "\n\\end{document}\n"
    return doc

# ─────────────────────────────────── DIFF RENDERER ───────────────────────────
def _text_summary(payload: dict) -> str:
    lines = []
    lines.append(payload.get("summary",""))
    for e in payload.get("experience",[]):
        lines.append(f"{e.get('title','')} at {e.get('company','')}")
        for b in (e.get("bullets") or []):
            lines.append(f"  • {b}")
    for s in payload.get("skills",[]):
        lines.append(f"{s.get('category','')}: {s.get('items','')}")
    for pr in payload.get("projects",[]):
        lines.append(f"[Project] {pr.get('name','')}: {pr.get('desc','')}")
    return "\n".join(lines)


def _render_diff(before_text: str, after_text: str):
    before_lines = before_text.splitlines()
    after_lines  = after_text.splitlines()
    matcher = difflib.SequenceMatcher(None, before_lines, after_lines)

    before_html = after_html = ""
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            for line in before_lines[i1:i2]:
                before_html += f'<div class="diff-line same">{line or "&nbsp;"}</div>'
            for line in after_lines[j1:j2]:
                after_html  += f'<div class="diff-line same">{line or "&nbsp;"}</div>'
        elif op == "replace":
            for line in before_lines[i1:i2]:
                before_html += f'<div class="diff-line removed">{line or "&nbsp;"}</div>'
            for line in after_lines[j1:j2]:
                after_html  += f'<div class="diff-line added">{line or "&nbsp;"}</div>'
        elif op == "delete":
            for line in before_lines[i1:i2]:
                before_html += f'<div class="diff-line removed">{line or "&nbsp;"}</div>'
        elif op == "insert":
            for line in after_lines[j1:j2]:
                after_html  += f'<div class="diff-line added">{line or "&nbsp;"}</div>'

    st.markdown(f"""
    <div class="diff-wrap">
        <div class="diff-col before"><h4>BEFORE</h4>{before_html}</div>
        <div class="diff-col after"><h4>AFTER (Tailored)</h4>{after_html}</div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────── STEP PILLS ──────────────────────────────
STEPS = ["Job Input", "Your Profile", "Tailor & Diff", "Export"]

def render_steps():
    pills = ""
    for i, name in enumerate(STEPS, 1):
        cls = "active" if i == st.session_state.jt_step else \
              "done"   if i <  st.session_state.jt_step else ""
        pills += f'<div class="step-pill {cls}">{i}. {name}</div>'
    st.markdown(f'<div class="step-row">{pills}</div>', unsafe_allow_html=True)

# ─────────────────────────────────── STEP 1 — JOB INPUT ──────────────────────
def step_job_input():
    st.markdown("""
    <div class="hero">
        <h2>Paste the Job. Get a Tailored Resume.</h2>
        <p>LinkedIn URL, any job board URL, or raw JD text - we handle all three.</p>
    </div>
    """, unsafe_allow_html=True)

    mode = st.radio("Input method", ["Paste URL", "Paste JD Text"], horizontal=True)

    jd_text = ""
    if mode == "Paste URL":
        url = st.text_input("Job URL",
                            value=st.session_state.jt_jd_url,
                            placeholder="https://www.linkedin.com/jobs/view/...")
        if url and url != st.session_state.jt_jd_url:
            with st.spinner("Fetching job description…"):
                fetched = _scrape_url(url)
                if fetched.startswith("ERROR"):
                    st.error(f"Could not fetch URL: {fetched}")
                else:
                    st.session_state.jt_jd_url  = url
                    st.session_state.jt_jd_text  = fetched
                    st.success(f"Fetched {len(fetched)} characters from URL.")
        jd_text = st.session_state.jt_jd_text
        if jd_text:
            with st.expander("Preview fetched text"):
                st.text(jd_text[:1500] + ("…" if len(jd_text) > 1500 else ""))
    else:
        jd_text = st.text_area(
            "Paste Job Description",
            value=st.session_state.jt_jd_text,
            height=280,
            placeholder="Paste the full job description here — requirements, responsibilities, everything…",
        )
        st.session_state.jt_jd_text = jd_text

    _, col_next = st.columns([3,1])
    if col_next.button("Next →", type="primary", use_container_width=True):
        if not jd_text or len(jd_text.strip()) < 50:
            st.error("Please provide a job description (at least 50 characters)."); return

        with st.spinner("🤖 Parsing job requirements…"):
            try:
                raw = llm_call(JD_PARSE_PROMPT.format(jd_text=jd_text[:6000]))
                raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
                raw = re.sub(r"\n?```$", "", raw).strip()
                job_info = json.loads(raw)
                st.session_state.jt_job_info = job_info
            except Exception as e:
                st.warning(f"JD parsing partially failed ({e}), continuing with raw text.")
                st.session_state.jt_job_info = {"job_title": "Role", "keywords": []}

        st.session_state.jt_jd_text = jd_text
        st.session_state.jt_step    = 2
        st.rerun()

    if st.session_state.jt_job_info:
        ji = st.session_state.jt_job_info
        st.markdown("---")
        col1, col2 = st.columns(2)
        col1.markdown(f"**Role detected:** {ji.get('job_title','—')}")
        col1.markdown(f"**Company:** {ji.get('company','—')}")
        col1.markdown(f"**Seniority:** {ji.get('seniority','—')}")
        col2.markdown(f"**Experience required:** {ji.get('experience_required','—')}")
        kws = ji.get("keywords", []) or ji.get("required_skills", [])
        if kws:
            pills = " ".join(f'<span class="kw-pill kw-hit">{k}</span>' for k in kws[:20])
            st.markdown(f"**Key ATS keywords:**<br><div class='kw-wrap'>{pills}</div>",
                        unsafe_allow_html=True)

# ─────────────────────────────────── STEP 2 — PROFILE (CHAT + FORM) ──────────
def step_profile():
    st.markdown("### 👤 Your Profile")

    # ── Check if builder data exists ──
    has_builder = bool(st.session_state.get("rb_personal", {}).get("first_name"))
    has_jt_data = bool(st.session_state.get("jt_personal", {}).get("first_name"))

    if has_builder:
        p = st.session_state.rb_personal
        st.success(
            f"✅ Using resume from Resume Builder — "
            f"**{p.get('first_name','')} {p.get('last_name','')}** · "
            f"{len(st.session_state.get('rb_experiences',[]))} roles · "
            f"{len(st.session_state.get('rb_educations',[]))} education"
        )
        col_use, col_new = st.columns(2)
        if col_use.button("✅ Use This & Continue", type="primary", use_container_width=True):
            st.session_state.jt_step = 3; st.rerun()
        if not col_new.button("🔄 Enter Different Profile", use_container_width=True):
            _show_profile_form(expanded=False)
            col_back, _, col_next = st.columns([1,2,1])
            if col_back.button("← Back", key="back_2a"):
                st.session_state.jt_step = 1; st.rerun()
            return

    # ── CHAT FILL section ──
    st.markdown("""
    <div style="background:linear-gradient(135deg,#1a1d2e,#13151f);border:1.5px solid #6366f1;
                border-radius:12px;padding:.9rem 1.4rem;margin-bottom:1rem;">
        <span style="font-family:Syne,sans-serif;font-weight:700;color:#a5b4fc;font-size:.9rem;">
            Fastest way: just paste your resume or describe yourself below
        </span>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.jt_chat:
        bubbles = ""
        for msg in st.session_state.jt_chat:
            cls     = "ai" if msg["role"] == "assistant" else "user"
            content = msg["content"].replace("[READY]", "").strip()
            bubbles += f'<div class="bubble {cls}">{content}</div>'
        st.markdown(f'<div class="chat-wrap">{bubbles}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="bubble ai">👋 Hi! Paste your resume, LinkedIn summary, or just tell me about '
            'yourself — work history, education, skills, projects. I\'ll extract everything automatically '
            'and pre-fill the form below.</div>',
            unsafe_allow_html=True,
        )

    user_msg = st.text_area(
        "Your message",
        placeholder=(
           "e.g.  I'm Yuvraj Kumar, yuvrajkumar.dev@gmail.com, Gurgaon, India.\n"
            "Working as AI Engineer at Stealth AI Startup, built Resumate: a resume building tool.\n"
            "Skills: Python, Machine Learning, Docker. Target: AI Engineer."
        ),
        height=150, key="jt_chat_box", label_visibility="collapsed",
    )

    col_send, col_skip = st.columns([2,1])
    send_clicked = col_send.button("Send ✉", type="primary", use_container_width=True)
    skip_clicked = col_skip.button("Skip → fill form manually", use_container_width=True)

    if send_clicked and user_msg.strip():
        st.session_state.jt_chat.append({"role": "user", "content": user_msg.strip()})
        history_text = "\n".join(
            f"{'User' if m['role']=='user' else 'Assistant'}: {m['content']}"
            for m in st.session_state.jt_chat
        )
        with st.spinner("Extracting your profile…"):
            ai_reply = llm_call(f"{CHAT_SYSTEM}\n\nConversation:\n{history_text}", model="llama-3.1-8b-instant")
            st.session_state.jt_chat.append({"role": "assistant", "content": ai_reply})
            all_user = "\n".join(m["content"] for m in st.session_state.jt_chat if m["role"] == "user")
            try:
                raw = llm_call(EXTRACT_PROMPT.format(user_input=all_user), model="llama-3.1-8b-instant").strip()
                raw = re.sub(r"^```[a-z]*\n?", "", raw)
                raw = re.sub(r"\n?```$", "", raw).strip()
                data = json.loads(raw)
                st.session_state.jt_extracted_data = data
                _sync_extracted_data(data)
            except Exception:
                pass
        st.rerun()

    # ── Preview extracted ──
    if st.session_state.jt_extracted_data:
        d = st.session_state.jt_extracted_data
        p = d.get("personal", {})
        with st.expander("📋 Extracted Profile Preview"):
            st.json({
                "name":               f"{p.get('first_name','')} {p.get('last_name','')}".strip(),
                "email":              p.get("email",""),
                "target_role":        d.get("target_role",""),
                "experience_entries": len(d.get("experience",[])),
                "education_entries":  len(d.get("education",[])),
                "skill_categories":   len(d.get("skills",[])),
                "projects":           len(d.get("projects",[])),
            })

    st.markdown("---")
    # Manual form
    _show_profile_form(expanded=not (st.session_state.jt_extracted_data or has_jt_data))

    col_back, _, col_next = st.columns([1,2,1])
    if col_back.button("← Back", key="back_2b"):
        st.session_state.jt_step = 1; st.rerun()
    if col_next.button("Tailor Now ⚡", type="primary", use_container_width=True):
        st.session_state.jt_step = 3; st.rerun()


def _show_profile_form(expanded: bool = True):
    """Full profile form — mirrors the Resume Builder form."""
    with st.expander("✏️ Edit / Review Profile Details", expanded=expanded):
        st.caption("Review and edit your extracted details, or fill in manually.")

        # ── Personal ──
        p = st.session_state.jt_personal or st.session_state.get("rb_personal", {})
        st.markdown("**Personal Info**")
        c1, c2 = st.columns(2)
        first    = c1.text_input("First Name",  value=p.get("first_name",""), key="jt_fn")
        last     = c2.text_input("Last Name",   value=p.get("last_name",""),  key="jt_ln")
        email    = c1.text_input("Email",       value=p.get("email",""),      key="jt_em")
        phone    = c2.text_input("Phone",       value=p.get("phone",""),      key="jt_ph")
        location = c1.text_input("Location",    value=p.get("location",""),   key="jt_lo")
        linkedin = c2.text_input("LinkedIn",    value=p.get("linkedin",""),   key="jt_li")
        github   = c1.text_input("GitHub",      value=p.get("github",""),     key="jt_gh")
        website  = c2.text_input("Website",     value=p.get("website",""),    key="jt_ws")

        summary = st.text_area("Current Summary",
                               value=st.session_state.get("rb_summary") or st.session_state.jt_summary,
                               height=80, key="jt_sm",
                               placeholder="Your current professional summary…")

        # ── Experience ──
        st.markdown("**Work Experience**")
        exps = list(st.session_state.get("rb_experiences") or st.session_state.jt_experiences or [])
        for idx, exp in enumerate(exps):
            with st.expander(f"🏢 {exp.get('title','Role')} @ {exp.get('company','')}"):
                exp["title"]    = st.text_input("Title",    value=exp.get("title",""),    key=f"jt_et{idx}")
                exp["company"]  = st.text_input("Company",  value=exp.get("company",""),  key=f"jt_ec{idx}")
                exp["location"] = st.text_input("Location", value=exp.get("location",""), key=f"jt_elo{idx}")
                exp["duration"] = st.text_input("Duration", value=exp.get("duration",""), key=f"jt_ed{idx}")
                exp["bullets"]  = st.text_area(
                    "Bullets (one per line)",
                    value=exp.get("bullets","") if isinstance(exp.get("bullets"),str)
                          else "\n".join(exp.get("bullets",[])),
                    key=f"jt_eb{idx}", height=100)
                if st.button("🗑 Remove", key=f"jt_rem_{idx}"):
                    exps.pop(idx); st.rerun()
        if st.button("➕ Add Role", key="jt_add_exp"):
            exps.append({"title":"","company":"","location":"","duration":"","bullets":""})
            st.session_state.jt_experiences = exps; st.rerun()

        # ── Education ──
        st.markdown("**Education**")
        edus = list(st.session_state.get("rb_educations") or st.session_state.jt_educations or [])
        for idx, edu in enumerate(edus):
            with st.expander(f"🎓 {edu.get('degree','')} @ {edu.get('institution','')}"):
                edu["degree"]      = st.text_input("Degree",      value=edu.get("degree",""),      key=f"jt_deg{idx}")
                edu["field"]       = st.text_input("Field",        value=edu.get("field",""),       key=f"jt_fld{idx}")
                edu["institution"] = st.text_input("Institution",  value=edu.get("institution",""), key=f"jt_ins{idx}")
                edu["duration"]    = st.text_input("Duration",     value=edu.get("duration",""),    key=f"jt_ddu{idx}")
                edu["gpa"]         = st.text_input("GPA (opt)",    value=edu.get("gpa",""),         key=f"jt_gpa{idx}")
                edu["extras"]      = st.text_area("Honours/Notes", value=edu.get("extras",""),      key=f"jt_ext{idx}", height=60)
                if st.button("🗑 Remove", key=f"jt_edu_rem_{idx}"):
                    edus.pop(idx); st.rerun()
        if st.button("➕ Add Education", key="jt_add_edu"):
            edus.append({"degree":"","field":"","institution":"","duration":"","gpa":"","extras":""})
            st.session_state.jt_educations = edus; st.rerun()

        # ── Skills ──
        st.markdown("**Skills**")
        sks = list(st.session_state.get("rb_skills") or st.session_state.jt_skills or [])
        for idx, sk in enumerate(sks):
            c1, c2, c3 = st.columns([2,4,.4])
            sk["category"] = c1.text_input("Category", value=sk.get("category",""), key=f"jt_sc{idx}", placeholder="Languages")
            sk["items"]    = c2.text_input("Items",    value=sk.get("items",""),    key=f"jt_si{idx}", placeholder="Python, Go")
            if c3.button("✕", key=f"jt_srm{idx}"): sks.pop(idx); st.rerun()
        if st.button("➕ Skill Category", key="jt_add_sk"):
            sks.append({"category":"","items":""}); st.rerun()

        # ── Projects ──
        st.markdown("**Projects**")
        prs = list(st.session_state.get("rb_projects") or st.session_state.jt_projects or [])
        for idx, pr in enumerate(prs):
            with st.expander(f"🚀 {pr.get('name','Untitled')}"):
                pr["name"] = st.text_input("Name",  value=pr.get("name",""), key=f"jt_pn{idx}")
                pr["tech"] = st.text_input("Stack", value=pr.get("tech",""), key=f"jt_pt{idx}")
                pr["url"]  = st.text_input("URL",   value=pr.get("url",""),  key=f"jt_pu{idx}")
                pr["desc"] = st.text_area("Description", value=pr.get("desc",""), key=f"jt_pd{idx}", height=70)
                if st.button("🗑 Remove", key=f"jt_prm{idx}"): prs.pop(idx); st.rerun()
        if st.button("➕ Add Project", key="jt_add_pr"):
            prs.append({"name":"","tech":"","url":"","desc":""}); st.rerun()

        # ── Certifications ──
        st.markdown("**Certifications**")
        certs = list(st.session_state.get("rb_certs") or st.session_state.jt_certs or [])
        for idx, c in enumerate(certs):
            c1, c2, c3, c4 = st.columns([3,3,2,.4])
            c["name"]   = c1.text_input("Certificate", value=c.get("name",""),   key=f"jt_cn{idx}")
            c["issuer"] = c2.text_input("Issuer",      value=c.get("issuer",""), key=f"jt_ci{idx}")
            c["date"]   = c3.text_input("Date",        value=c.get("date",""),   key=f"jt_cd{idx}")
            if c4.button("✕", key=f"jt_crm{idx}"): certs.pop(idx); st.rerun()
        if st.button("➕ Add Cert", key="jt_add_cert"):
            certs.append({"name":"","issuer":"","date":""}); st.rerun()

        # ── Languages ──
        st.markdown("**Languages**")
        langs = list(st.session_state.get("rb_langs") or st.session_state.jt_langs or [])
        for idx, l in enumerate(langs):
            c1, c2, c3 = st.columns([3,3,.4])
            l["language"]    = c1.text_input("Language",    value=l.get("language",""),    key=f"jt_ll{idx}")
            l["proficiency"] = c2.text_input("Proficiency", value=l.get("proficiency",""), key=f"jt_lp{idx}")
            if c3.button("✕", key=f"jt_lrm{idx}"): langs.pop(idx); st.rerun()
        if st.button("➕ Language", key="jt_add_lang"):
            langs.append({"language":"","proficiency":""}); st.rerun()

        # ── Save ──
        if st.button("💾 Save Profile", key="jt_save", type="primary"):
            st.session_state.jt_personal = dict(
                first_name=first, last_name=last, email=email, phone=phone,
                location=location, linkedin=linkedin, github=github, website=website,
            )
            st.session_state.jt_summary     = summary
            st.session_state.jt_experiences = exps
            st.session_state.jt_educations  = edus
            st.session_state.jt_skills      = sks
            st.session_state.jt_projects    = prs
            st.session_state.jt_certs       = certs
            st.session_state.jt_langs       = langs
            st.success("✅ Profile saved!")

# ─────────────────────────────────── STEP 3 — TAILOR & DIFF ──────────────────
def step_tailor():
    st.markdown("### ⚡ AI Tailoring Your Resume…")

    ji        = st.session_state.jt_job_info
    jd_text   = st.session_state.jt_jd_text
    seniority = ji.get("seniority", "mid")

    original = _build_payload_from_state()
    st.session_state.jt_original_payload = original

    # ── Run tailoring if not already done ──
    if not st.session_state.jt_tailored_payload:
        col_back, _ = st.columns([1,4])
        if col_back.button("← Back"):
            st.session_state.jt_step = 2; st.rerun()

        with st.spinner("🤖 AI is crafting your perfect resume — ~20-40 seconds…"):
            try:
                prompt = TAILOR_PROMPT.format(
                    job_info=json.dumps(ji, indent=2),
                    jd_text=jd_text[:5000],
                    resume_json=json.dumps(original, indent=2),
                    seniority=seniority,
                )
                raw = llm_call(prompt, model="llama-3.3-70b-versatile")
                raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
                raw = re.sub(r"\n?```$", "", raw).strip()
                # Handle truncated JSON gracefully
                try:
                    result = json.loads(raw)
                except json.JSONDecodeError:
                    # Try to extract up to last complete object
                    last_brace = raw.rfind("}")
                    if last_brace > 0:
                        result = json.loads(raw[:last_brace+1])
                    else:
                        raise
            except Exception as e:
                st.error(f"Tailoring failed: {e}")
                st.info("Tip: Make sure your GROQ_API_KEY is set and valid.")
                return

        # ── Build tailored payload: start from result's complete resume ──
        
        tailored = {}

        # Personal — use result if present, fallback to original
        tailored["personal"] = result.get("personal") or original.get("personal", {})

        # Summary — from result
        tailored["summary"] = result.get("summary", original.get("summary",""))

        # Experience — result returns full experience array with bullets
        if result.get("experience"):
            tailored["experience"] = result["experience"]
        else:
            # Legacy fallback: merge bullets from result["bullets"] into original experience
            exp_copy = json.loads(json.dumps(original.get("experience",[])))
            all_bullets = result.get("bullets", [])
            bi = 0
            for exp in exp_copy:
                orig_count = max(len(exp.get("bullets", [])), 3)
                new_bullets = [b for b in all_bullets[bi:bi+orig_count] if str(b).strip()]
                if new_bullets:
                    exp["bullets"] = new_bullets
                bi += orig_count
            tailored["experience"] = exp_copy

        # Education - preserve original exactly (never modify education)
        tailored["education"] = result.get("education") or original.get("education", [])

        # Skills - from result (enriched), fallback to original
        enriched = result.get("skills") or result.get("enriched_skills", [])
        if enriched:
            
            normalized = []
            for s in enriched:
                items = s.get("items","")
                if isinstance(items, list):
                    items = ", ".join(str(i) for i in items if str(i).strip())
                normalized.append({"category": s.get("category",""), "items": items})
            tailored["skills"] = normalized
        else:
            tailored["skills"] = original.get("skills", [])

        # Projects — from result
        if result.get("projects"):
            tailored["projects"] = result["projects"]
        else:
            # Fallback: apply project_descs to original projects
            proj_copy = json.loads(json.dumps(original.get("projects",[])))
            for i, pr in enumerate(proj_copy):
                descs = result.get("project_descs", [])
                if i < len(descs) and descs[i]:
                    pr["desc"] = descs[i]
            tailored["projects"] = proj_copy

        # Certifications & Languages — preserve original
        tailored["certifications"] = result.get("certifications") or original.get("certifications", [])
        tailored["languages"]      = result.get("languages")      or original.get("languages", [])

        # Achievements (fresher fallback)
        tailored["achievements"] = result.get("achievements", [])

        st.session_state.jt_tailored_payload = tailored
        st.session_state.jt_diff             = result.get("changes", [])
        st.session_state.jt_ats_score        = result.get("ats_score", 0)
        st.session_state.jt_keywords_hit     = result.get("keywords_matched", [])
        st.session_state.jt_keywords_miss    = result.get("keywords_missing", [])
        st.rerun()

    # ── Show results ──
    tailored = st.session_state.jt_tailored_payload
    original = st.session_state.jt_original_payload
    changes  = st.session_state.jt_diff
    score    = st.session_state.jt_ats_score
    kw_hit   = st.session_state.jt_keywords_hit
    kw_miss  = st.session_state.jt_keywords_miss

    st.success(f"✅ Resume tailored for: **{ji.get('job_title','Role')}** at **{ji.get('company','Company')}**")

    # ── ATS Score + Keywords ──
    col_score, col_kw = st.columns([1, 2])
    with col_score:
        st.markdown(f"""
        <div class="score-wrap">
            <div class="score-num">{score}</div>
            <div class="score-label">ATS Score / 100</div>
        </div>
        """, unsafe_allow_html=True)

    with col_kw:
        if kw_hit:
            pills = " ".join(f'<span class="kw-pill kw-hit">✓ {k}</span>' for k in kw_hit[:15])
            st.markdown(f"**Keywords matched:**<br><div class='kw-wrap'>{pills}</div>",
                        unsafe_allow_html=True)
        if kw_miss:
            pills = " ".join(f'<span class="kw-pill kw-miss">✗ {k}</span>' for k in kw_miss[:10])
            st.markdown(f"**Still missing** (consider adding manually):<br><div class='kw-wrap'>{pills}</div>",
                        unsafe_allow_html=True)

    st.markdown("---")

    # ── What Changed & Why ──
    if changes:
        st.markdown("### 📋 What Changed & Why")
        impact_order = {"high": 0, "medium": 1, "low": 2}
        sorted_changes = sorted(changes, key=lambda c: impact_order.get(c.get("impact","low"), 2))
        impact_color = {"high": "#f87171", "medium": "#fbbf24", "low": "#60a5fa"}

        html = '<div class="timeline">'
        for c in sorted_changes[:12]:
            imp   = c.get("impact","medium")
            color = impact_color.get(imp, "#60a5fa")
            html += f"""
            <div class="tl-item">
                <div class="tl-dot" style="background:{color}"></div>
                <div class="tl-title">{c.get('section','—')}
                    <span style="font-size:.65rem;color:{color};margin-left:.4rem">
                        {imp.upper()} IMPACT
                    </span>
                </div>
                <div class="tl-body">
                    <strong>What:</strong> {c.get('what','')}<br>
                    <strong>Why:</strong> {c.get('why','')}
                </div>
            </div>"""
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

    st.markdown("---")

    # ── Preview tailored content ──
    st.markdown("### 👁 Tailored Resume Preview")
    with st.expander("📝 Summary"):
        st.write(tailored.get("summary","—"))

    with st.expander("💼 Experience"):
        for exp in tailored.get("experience",[]):
            st.markdown(f"**{exp.get('title','')}** @ {exp.get('company','')} · {exp.get('duration','')}")
            for b in (exp.get("bullets") or []):
                st.markdown(f"- {b}")

    with st.expander("🛠 Skills"):
        for s in tailored.get("skills",[]):
            st.markdown(f"**{s.get('category','')}:** {s.get('items','')}")

    with st.expander("🚀 Projects"):
        for pr in tailored.get("projects",[]):
            st.markdown(f"**{pr.get('name','')}** — {pr.get('desc','')}")

    st.markdown("---")

    # ── Before / After Diff ──
    st.markdown("### 🔄 Before vs After")
    before_text = _text_summary(original)
    after_text  = _text_summary(tailored)
    _render_diff(before_text, after_text)

    st.markdown("---")
    col_back, _, col_next = st.columns([1,2,1])
    if col_back.button("← Back / Change JD"):
        st.session_state.jt_tailored_payload = {}
        st.session_state.jt_step = 1; st.rerun()
    if col_next.button("Generate PDF →", type="primary", use_container_width=True):
        st.session_state.jt_step = 4; st.rerun()

    if st.button("🔄 Re-tailor with same JD"):
        st.session_state.jt_tailored_payload = {}
        st.rerun()

# ─────────────────────────────────── STEP 4 — EXPORT ─────────────────────────
def step_export():
    st.markdown("### 📄 Export Tailored Resume")

    tailored = st.session_state.jt_tailored_payload
    ji       = st.session_state.jt_job_info

    if not tailored:
        st.warning("No tailored resume yet. Go back to Step 3.")
        if st.button("← Back"):
            st.session_state.jt_step = 3; st.rerun()
        return

    col_a, col_b = st.columns(2)
    style = col_a.selectbox("Template Style", ["banking", "classic", "casual"], key="jt_style")
    color = col_b.selectbox("Accent Colour",  ["blue","green","orange","red","grey"],    key="jt_color")

    col_back, _, col_gen = st.columns([1,2,1])
    if col_back.button("← Back"):
        st.session_state.jt_step = 3; st.rerun()

    # Auto-generate on first arrival
    if not st.session_state.jt_latex:
        with st.spinner("📐 Building LaTeX…"):
            latex = _build_latex(tailored, style, color)
            st.session_state.jt_latex = latex
        with st.spinner("📄 Compiling PDF…"):
            pdf = _compile_latex(latex)
            st.session_state.jt_pdf = pdf if pdf else b""
            if pdf:
                st.success("✅ PDF ready!")
            else:
                st.warning("PDF compilation failed. Download .tex and use Overleaf.")

    if col_gen.button("🔄 Recompile with new style", use_container_width=True):
        st.session_state.jt_latex = ""
        st.session_state.jt_pdf   = b""
        st.rerun()

    if st.session_state.jt_latex:
        job_slug = re.sub(r"[^a-z0-9]+", "_", ji.get("job_title","role").lower())[:30]

        col_pdf, col_tex = st.columns(2)
        if st.session_state.jt_pdf:
            col_pdf.download_button(
                "⬇ Download Tailored PDF",
                data=st.session_state.jt_pdf,
                file_name=f"resume_{job_slug}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            col_pdf.info("PDF unavailable")

        col_tex.download_button(
            "⬇ Download .tex",
            data=st.session_state.jt_latex,
            file_name=f"resume_{job_slug}.tex",
            mime="text/plain",
            use_container_width=True,
        )

        with st.expander("👁 Preview LaTeX"):
            st.code(st.session_state.jt_latex, language="latex")

        st.info("💡 Open the .tex on [Overleaf](https://overleaf.com) for live editing & free PDF export.")

        if user:
            if st.button("💾 Save to My Account"):
                try:
                    from supabase_client import supabase
                    supabase.table("resume_builds").insert({
                        "user_id":    user.id,
                        "latex":      st.session_state.jt_latex,
                        "target_role": ji.get("job_title",""),
                        "company":    ji.get("company",""),
                    }).execute()
                    st.success("Saved to your account!")
                except Exception as e:
                    st.error(f"Save failed: {e}")
        else:
            st.info("🔐 Login to save tailored resumes to your account")

        st.markdown("---")
        st.markdown("""
        <div style="background:#13151f;border:1.5px solid #2a2d42;border-radius:12px;
                    padding:1.2rem;text-align:center;">
            <p style="color:#7c85a8;font-size:.85rem;margin:0 0 .5rem">
                🚀 Got a great resume? Share Resumate with a friend who's job hunting!
            </p>
            <a href="https://resumate.onrender.com" target="_blank"
               style="color:#8b5cf6;font-weight:700;font-size:.9rem;">
               resumate.onrender.com
            </a>
        </div>
        """, unsafe_allow_html=True)


# router
render_steps()

step = st.session_state.jt_step
if   step == 1: step_job_input()
elif step == 2: step_profile()
elif step == 3: step_tailor()
elif step == 4: step_export()

st.markdown("---")
if st.button("🔁 Start Over"):
    for k in list(st.session_state.keys()):
        if k.startswith("jt_"):
            del st.session_state[k]
    st.rerun()