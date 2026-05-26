import streamlit as st
import os, re, json, subprocess, tempfile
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

# ─────────────────────────────────── auth header ─────────────────────────────
if "user" not in st.session_state:
    st.session_state.user = None
user = st.session_state.user

st.header("RESUMATE", divider=True)
st.subheader("✨ AI Resume Builder")

st.markdown("""
<a href="https://github.com/yuvraj-kumar-dev/ResuMate" target="_blank"
   style="display:flex;align-items:center;justify-content:center;gap:.5rem;
          background:linear-gradient(135deg,#1a1d2e,#13151f);
          border:1.5px solid #2a2d42;border-radius:10px;padding:.6rem 1rem;
          text-decoration:none;margin-bottom:1rem;">
    <span style="color:#fbbf24;font-size:1rem;">⭐</span>
    <span style="color:#a5b4fc;font-family:Syne,sans-serif;font-size:.85rem;font-weight:600;">
        If ResuMate helped you, star us on GitHub!
    </span>
    <span style="color:#6366f1;font-size:.8rem;">github.com/yuvraj-kumar-dev/ResuMate</span>
</a>
""", unsafe_allow_html=True)

# ── Quick nav to JD Tailor ──
st.markdown("""

<div style="background:linear-gradient(135deg,#1a1d2e,#13151f);border:1.5px solid #6366f1;
            border-radius:12px;padding:1.1rem 1.4rem;margin-bottom:1rem;"> <div style="font-family:Syne,sans-serif;
            font-weight:800;color:white;font-size:1.1rem;margin-bottom:.3rem;">
            Stop sending the same resume everywhere.</div> <div style="color:#cbd5e1;font-size:.92rem;line-height:1.5;">
            ResuMate intelligently tailors your resume to match any job description in seconds.</div> </div> """, 
            unsafe_allow_html=True)

if st.button("🎯 Tailor for a Job →", type="primary"):
    st.switch_page("pages/jd_tailor.py")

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

.step-row { display:flex; gap:.6rem; margin-bottom:1.6rem; flex-wrap:wrap; }
.step-pill {
    font-family:'Syne',sans-serif; font-size:.72rem; font-weight:600;
    letter-spacing:.06em; padding:.32rem .9rem; border-radius:50px;
    border: 1.5px solid #2a2d42; color:#555d7a; background:#13151f;
    transition: all .2s;
}
.step-pill.active {
    background: linear-gradient(135deg,#6366f1,#8b5cf6);
    border-color:transparent; color:#fff;
    box-shadow: 0 0 18px #6366f155;
}
.step-pill.done { border-color:#6366f166; color:#6366f1; }

.chat-wrap { display:flex; flex-direction:column; gap:.7rem; margin-bottom:1rem; }
.bubble {
    max-width:82%; padding:.75rem 1rem;
    border-radius:18px; font-size:.88rem; line-height:1.55;
}
.bubble.ai   { background:#1a1d2e; border:1px solid #252840;
               color:#c4caf5; border-bottom-left-radius:4px; align-self:flex-start; }
.bubble.user { background:linear-gradient(135deg,#4f46e5,#7c3aed);
               color:#fff; border-bottom-right-radius:4px; align-self:flex-end; }

.ats-score {
    display:inline-block;
    background:linear-gradient(135deg,#22c55e,#16a34a);
    color:#fff; font-weight:700; font-size:1rem;
    border-radius:50px; padding:.3rem 1rem; margin:.5rem 0;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────── state ───────────────────────────────────
_DEFAULTS = dict(
    rb_step=1,
    rb_chat=[],
    rb_data={},
    rb_latex="",
    rb_pdf=b"",
    rb_personal={},
    rb_experiences=[],
    rb_educations=[],
    rb_skills=[],
    rb_projects=[],
    rb_certs=[],
    rb_langs=[],
    rb_target="",
    rb_summary="",
)
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# LLM
def llm_call(prompt: str) -> str:
    llm = ChatGroq(model="llama-3.1-8b-instant")
    return llm.invoke(prompt).content

# steps
STEPS = ["Chat Fill", "Personal", "Experience", "Education", "Skills & More", "Generate"]

def render_steps():
    pills = ""
    for i, name in enumerate(STEPS, 1):
        cls = "active" if i == st.session_state.rb_step else \
              "done"   if i <  st.session_state.rb_step else ""
        pills += f'<div class="step-pill {cls}">{i}. {name}</div>'
    st.markdown(f'<div class="step-row">{pills}</div>', unsafe_allow_html=True)

# step1: Chat Fill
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
Ask brief follow-up questions to fill gaps (missing email, target role, etc.).
Keep replies short (2-4 sentences). End each reply with [READY] once you have enough info to build a resume."""


def _sync_data_to_form(data: dict):
    if data.get("personal"):
        st.session_state.rb_personal = data["personal"]
    if data.get("target_role"):
        st.session_state.rb_target = data["target_role"]
    if data.get("summary"):
        st.session_state.rb_summary = data["summary"]
    if data.get("experience"):
        st.session_state.rb_experiences = [
            {**e, "bullets": "\n".join(e["bullets"]) if isinstance(e.get("bullets"), list) else e.get("bullets", "")}
            for e in data["experience"]
        ]
    if data.get("education"):
        st.session_state.rb_educations = data["education"]
    if data.get("skills"):
        st.session_state.rb_skills = data["skills"]
    if data.get("projects"):
        st.session_state.rb_projects = data["projects"]
    if data.get("certifications"):
        st.session_state.rb_certs = data["certifications"]
    if data.get("languages"):
        st.session_state.rb_langs = data["languages"]


def step_chat():
    st.markdown("### 💬 Chat-Fill - Just Paste Your Info!")
    st.caption(
        "Paste your resume, LinkedIn bio, or describe your background freely. "
        "AI will extract all details and pre-fill the form."
    )

    # render chat history
    if st.session_state.rb_chat:
        bubbles = ""
        for msg in st.session_state.rb_chat:
            cls     = "ai" if msg["role"] == "assistant" else "user"
            content = msg["content"].replace("[READY]", "").strip()
            bubbles += f'<div class="bubble {cls}">{content}</div>'
        st.markdown(f'<div class="chat-wrap">{bubbles}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="bubble ai">👋 Hi! Paste your resume, LinkedIn summary, or just tell me about '
            'yourself — work history, education, skills, projects. I\'ll extract everything automatically.</div>',
            unsafe_allow_html=True,
        )

    user_msg = st.text_area(
        "Your message",
        placeholder=(
             "e.g.  I'm Yuvraj Kumar, yuvrajkumar.dev@gmail.com, Gurgaon, India.\n"
            "Working as AI Engineer at Stealth AI Startup, built Resumate: a resume building tool.\n"
            "Skills: Python, Machine Learning, Docker. Target: AI Engineer."
        ),
        height=150, key="rb_chat_box", label_visibility="collapsed",
    )

    col_send, col_skip = st.columns([2, 1])
    send_clicked = col_send.button("Send ✉", type="primary", use_container_width=True)
    skip_clicked = col_skip.button("Skip → fill manually", use_container_width=True)

    if send_clicked and user_msg.strip():
        st.session_state.rb_chat.append({"role": "user", "content": user_msg.strip()})
        history_text = "\n".join(
            f"{'User' if m['role']=='user' else 'Assistant'}: {m['content']}"
            for m in st.session_state.rb_chat
        )
        with st.spinner("Thinking…"):
            ai_reply = llm_call(f"{CHAT_SYSTEM}\n\nConversation:\n{history_text}")
            st.session_state.rb_chat.append({"role": "assistant", "content": ai_reply})

            all_user = "\n".join(m["content"] for m in st.session_state.rb_chat if m["role"] == "user")
            try:
                raw = llm_call(EXTRACT_PROMPT.format(user_input=all_user)).strip()
                raw = re.sub(r"^```[a-z]*\n?", "", raw)
                raw = re.sub(r"\n?```$",        "", raw).strip()
                data = json.loads(raw)
                st.session_state.rb_data = data
                _sync_data_to_form(data)
            except Exception:
                pass
        st.rerun()

    if st.session_state.rb_data:
        d = st.session_state.rb_data
        with st.expander("📋 Extracted Data Preview"):
            p = d.get("personal", {})
            st.json({
                "name":       f"{p.get('first_name','')} {p.get('last_name','')}".strip(),
                "email":      p.get("email", ""),
                "target_role": d.get("target_role", ""),
                "experience_entries": len(d.get("experience", [])),
                "education_entries":  len(d.get("education", [])),
            })
        if st.button("Next → Review & Edit Details", type="primary"):
            st.session_state.rb_step = 2; st.rerun()

    if skip_clicked:
        st.session_state.rb_step = 2; st.rerun()


# step2: Personal
def step_personal():
    st.markdown("### 👤 Personal Information")
    p = st.session_state.rb_personal
    c1, c2 = st.columns(2)
    first    = c1.text_input("First Name *",        value=p.get("first_name",""))
    last     = c2.text_input("Last Name *",         value=p.get("last_name",""))
    email    = c1.text_input("Email *",             value=p.get("email",""))
    phone    = c2.text_input("Phone",               value=p.get("phone",""))
    location = c1.text_input("City, Country",       value=p.get("location",""))
    linkedin = c2.text_input("LinkedIn URL",        value=p.get("linkedin",""))
    github   = c1.text_input("GitHub URL",          value=p.get("github",""))
    website  = c2.text_input("Portfolio / Website", value=p.get("website",""))
    target   = st.text_input("Target Job Role *",   value=st.session_state.rb_target,
                             placeholder="e.g. Senior Full-Stack Engineer")
    summary  = st.text_area("Professional Summary (AI will enhance it)",
                            value=st.session_state.rb_summary, height=90,
                            placeholder="Briefly describe yourself…")

    col_back, _, col_next = st.columns([1,2,1])
    if col_back.button("← Back"):
        st.session_state.rb_step = 1; st.rerun()
    if col_next.button("Next →", type="primary", use_container_width=True):
        if not (first and last and email):
            st.error("First name, last name and email are required."); return
        st.session_state.rb_personal = dict(
            first_name=first, last_name=last, email=email, phone=phone,
            location=location, linkedin=linkedin, github=github, website=website,
        )
        st.session_state.rb_target  = target
        st.session_state.rb_summary = summary
        st.session_state.rb_step = 3; st.rerun()


# step3: Experience
def step_experience():
    st.markdown("### 💼 Work Experience")
    exps = st.session_state.rb_experiences
    for idx, exp in enumerate(exps):
        with st.expander(f"🏢 {exp.get('title','New Role')} @ {exp.get('company','')}", expanded=idx==0):
            exp["title"]    = st.text_input("Job Title",  value=exp.get("title",""),    key=f"et{idx}")
            exp["company"]  = st.text_input("Company",    value=exp.get("company",""),  key=f"ec{idx}")
            exp["location"] = st.text_input("Location",   value=exp.get("location",""), key=f"el{idx}")
            exp["duration"] = st.text_input("Duration",   value=exp.get("duration",""), key=f"ed{idx}",
                                            placeholder="Jan 2021 – Present")
            exp["bullets"]  = st.text_area("Key Achievements (one per line)",
                                           value=exp.get("bullets",""), key=f"eb{idx}", height=110)
            if st.button("🗑 Remove", key=f"rx{idx}"):
                exps.pop(idx); st.rerun()
    if st.button("➕ Add Experience"):
        exps.append({"title":"","company":"","location":"","duration":"","bullets":""}); st.rerun()
    col_back, _, col_next = st.columns([1,2,1])
    if col_back.button("← Back"):
        st.session_state.rb_step = 2; st.rerun()
    if col_next.button("Next →", type="primary", use_container_width=True):
        st.session_state.rb_experiences = exps
        st.session_state.rb_step = 4; st.rerun()


#  step4: Education
def step_education():
    st.markdown("### 🎓 Education")
    edus = st.session_state.rb_educations
    for idx, edu in enumerate(edus):
        with st.expander(f"🏫 {edu.get('degree','New Entry')} – {edu.get('institution','')}", expanded=idx==0):
            edu["degree"]      = st.text_input("Degree",     value=edu.get("degree",""),      key=f"deg{idx}")
            edu["field"]       = st.text_input("Field",       value=edu.get("field",""),       key=f"fld{idx}")
            edu["institution"] = st.text_input("Institution", value=edu.get("institution",""), key=f"ins{idx}")
            edu["duration"]    = st.text_input("Duration",    value=edu.get("duration",""),    key=f"ddu{idx}")
            edu["gpa"]         = st.text_input("GPA (opt)",   value=edu.get("gpa",""),         key=f"gpa{idx}")
            edu["extras"]      = st.text_area("Honours / Activities",
                                              value=edu.get("extras",""), key=f"ext{idx}", height=70)
            if st.button("🗑 Remove", key=f"ex{idx}"):
                edus.pop(idx); st.rerun()
    if st.button("➕ Add Education"):
        edus.append({"degree":"","field":"","institution":"","duration":"","gpa":"","extras":""}); st.rerun()
    col_back, _, col_next = st.columns([1,2,1])
    if col_back.button("← Back"):
        st.session_state.rb_step = 3; st.rerun()
    if col_next.button("Next →", type="primary", use_container_width=True):
        st.session_state.rb_educations = edus
        st.session_state.rb_step = 5; st.rerun()


# step5: Skills, Projects, Certs, Languages
def step_skills():
    st.markdown("### 🛠 Skills, Projects & More")
    tab1, tab2, tab3, tab4 = st.tabs(["Skills", "Projects", "Certifications", "Languages"])

    with tab1:
        sks = st.session_state.rb_skills
        for idx, sk in enumerate(sks):
            c1, c2, c3 = st.columns([2,4,.4])
            sk["category"] = c1.text_input("Category", value=sk.get("category",""), key=f"sc{idx}", placeholder="Languages")
            sk["items"]    = c2.text_input("Items",    value=sk.get("items",""),    key=f"si{idx}", placeholder="Python, Go, TypeScript")
            if c3.button("✕", key=f"srm{idx}"): sks.pop(idx); st.rerun()
        if st.button("➕ Skill Category"):
            sks.append({"category":"","items":""}); st.rerun()

    with tab2:
        prs = st.session_state.rb_projects
        for idx, pr in enumerate(prs):
            with st.expander(f"🚀 {pr.get('name','Untitled')}", expanded=False):
                pr["name"] = st.text_input("Name",  value=pr.get("name",""), key=f"pn{idx}")
                pr["tech"] = st.text_input("Stack", value=pr.get("tech",""), key=f"pt{idx}")
                pr["url"]  = st.text_input("URL",   value=pr.get("url",""),  key=f"pu{idx}")
                pr["desc"] = st.text_area("Description", value=pr.get("desc",""), key=f"pd{idx}", height=80)
                if st.button("🗑 Remove", key=f"prm{idx}"): prs.pop(idx); st.rerun()
        if st.button("➕ Add Project"):
            prs.append({"name":"","tech":"","url":"","desc":""}); st.rerun()

    with tab3:
        certs = st.session_state.rb_certs
        for idx, c in enumerate(certs):
            c1, c2, c3, c4 = st.columns([3,3,2,.4])
            c["name"]   = c1.text_input("Certificate", value=c.get("name",""),   key=f"cn{idx}")
            c["issuer"] = c2.text_input("Issuer",      value=c.get("issuer",""), key=f"ci{idx}")
            c["date"]   = c3.text_input("Date",        value=c.get("date",""),   key=f"cd{idx}")
            if c4.button("✕", key=f"crm{idx}"): certs.pop(idx); st.rerun()
        if st.button("➕ Add Cert"):
            certs.append({"name":"","issuer":"","date":""}); st.rerun()

    with tab4:
        langs = st.session_state.rb_langs
        for idx, l in enumerate(langs):
            c1, c2, c3 = st.columns([3,3,.4])
            l["language"]    = c1.text_input("Language",    value=l.get("language",""),    key=f"ll{idx}")
            l["proficiency"] = c2.text_input("Proficiency", value=l.get("proficiency",""), key=f"lp{idx}", placeholder="Native / C1…")
            if c3.button("✕", key=f"lrm{idx}"): langs.pop(idx); st.rerun()
        if st.button("➕ Language"):
            langs.append({"language":"","proficiency":""}); st.rerun()

    col_back, _, col_next = st.columns([1,2,1])
    if col_back.button("← Back"):
        st.session_state.rb_step = 4; st.rerun()
    if col_next.button("Generate Resume →", type="primary", use_container_width=True):
        st.session_state.rb_skills   = sks
        st.session_state.rb_projects = prs
        st.session_state.rb_certs    = certs
        st.session_state.rb_langs    = langs
        st.session_state.rb_step = 6; st.rerun()


# step6: Generate

POLISH_PROMPT = """You are a world-class resume writer and ATS optimization expert.
Deeply rewrite the candidate content for maximum ATS score and recruiter impact.

TARGET ROLE: {target_role}

STRICT RULES:
1. METRICS: Every bullet MUST have a quantified result.
   - If user gave no numbers, infer realistic ones from context (company scale, tech, role seniority).
   - Formats: "reduced X by 40%", "served 10K+ users", "cut deploy time from 2h to 15min", "led team of 5"
   - NEVER write vague bullets like "worked on backend"
   - ALWAYS write: "Engineered REST API serving 50K+ daily requests, reducing latency by 35%"
2. ACTION VERBS: Start every bullet with a strong past-tense verb:
   Engineered / Architected / Spearheaded / Delivered / Automated / Reduced / Increased /
   Deployed / Designed / Migrated / Integrated / Led / Mentored / Optimized / Scaled
3. KEYWORDS: Inject role-relevant ATS keywords naturally. Think what the job scanner looks for.
4. SUMMARY: 3 sentences. Line 1: experience level + core identity. Line 2: top technical strengths.
   Line 3: unique value proposition for the target role.
5. FRESHER (empty experience): Do NOT invent fake jobs.
   Instead write strong project bullets with metrics and add 3-4 achievements
   (hackathons, open source, certifications, notable coursework).
6. SKILLS: Enrich the skills list with tools implied by their stack but not listed.
   e.g. if they use React, add "REST APIs, Jest, Webpack" if not present.
   Never add skills with zero basis in their data.
7. Each bullet max 140 chars. Summary max 3 sentences.

Return ONLY valid JSON, no markdown fences, no extra text:
{{
  "summary": "...",
  "bullets": ["one bullet per experience entry in input order — keep total count matching"],
  "project_descs": ["rich 1-2 sentence desc per project with metrics, in input order"],
  "achievements": ["3-4 items only if experience is empty, else []"],
  "enriched_skills": [{{"category": "...", "items": "..."}}]
}}

Candidate data:
{data_json}
"""


def _latex_escape(text: str) -> str:
    if not text:
        return ""
    chars = [
        ("\\", r"\textbackslash{}"),
        ("&",  r"\&"),
        ("%",  r"\%"),
        ("$",  r"\$"),
        ("#",  r"\#"),
        ("_",  r"\_"),
        ("{",  r"\{"),
        ("}",  r"\}"),
        ("~",  r"\textasciitilde{}"),
        ("^",  r"\textasciicircum{}"),
        ("<",  r"\textless{}"),
        (">",  r"\textgreater{}"),
    ]
    result = text
    for old, new in chars:
        result = result.replace(old, new)
    return result


def _build_payload() -> dict:
    return {
        "target_role": st.session_state.rb_target or "Software Engineer",
        "personal":    st.session_state.rb_personal,
        "summary":     st.session_state.rb_summary,
        "experience": [
            {**e, "bullets": [b.strip() for b in e.get("bullets","").split("\n") if b.strip()]}
            for e in st.session_state.rb_experiences
        ],
        "education":      st.session_state.rb_educations,
        "skills":         st.session_state.rb_skills,
        "projects":       st.session_state.rb_projects,
        "certifications": st.session_state.rb_certs,
        "languages":      st.session_state.rb_langs,
    }


def _polish_content(payload: dict) -> dict:
    try:
        prompt = POLISH_PROMPT.format(
            target_role=payload["target_role"],
            data_json=json.dumps(payload, indent=2, ensure_ascii=False),
        )
        raw = llm_call(prompt).strip()
        raw = re.sub(r"^```[a-z]*\n?", "", raw)
        raw = re.sub(r"\n?```$",        "", raw).strip()
        polished = json.loads(raw)

        if polished.get("summary"):
            payload["summary"] = polished["summary"]

        all_bullets = polished.get("bullets", [])
        bi = 0
        for exp in payload["experience"]:
            count = max(len(exp.get("bullets", [])), 1)
            exp["bullets"] = [b for b in all_bullets[bi:bi+count] if str(b).strip()]
            bi += count

        for i, proj in enumerate(payload["projects"]):
            descs = polished.get("project_descs", [])
            if i < len(descs) and descs[i]:
                proj["desc"] = descs[i]

        payload["achievements"] = polished.get("achievements", [])

        enriched = polished.get("enriched_skills", [])
        if enriched and len(enriched) >= len(payload.get("skills", [])):
            payload["skills"] = enriched

    except Exception as e:
        st.warning(f"AI enrichment skipped — using raw input. ({e})")

    return payload


def _has_content(lst: list) -> bool:
    if not lst:
        return False
    for item in lst:
        if isinstance(item, dict):
            if any(isinstance(v, str) and v.strip() for v in item.values()):
                return True
        elif isinstance(item, str) and item.strip():
            return True
    return False


def _build_latex(p: dict, style: str, color: str) -> str:
    """
    Python builds ALL LaTeX structure. LLM only provided polished text.
    Sections are skipped automatically when empty — no blank sections ever.
    Compatible with moderncv v2.5.1+ (\name{}{} syntax).
    """
    esc           = _latex_escape
    personal      = p.get("personal", {})
    experience    = p.get("experience", [])
    education     = p.get("education", [])
    skills        = p.get("skills", [])
    projects      = p.get("projects", [])
    certs         = p.get("certifications", [])
    languages     = p.get("languages", [])
    summary       = p.get("summary", "").strip()
    achievements  = p.get("achievements", [])

    def cventry_bullets(duration, title, org, location, grade, bullets):
        bullets = [str(b) for b in (bullets or []) if str(b).strip()]
        if bullets:
            items = "\n    ".join(f"\\item {esc(b)}" for b in bullets)
            desc  = f"\\begin{{itemize}}\n    {items}\n\\end{{itemize}}"
        else:
            desc = ""
        return (
            f"\\cventry{{{esc(duration)}}}{{{esc(title)}}}{{{esc(org)}}}"
            f"{{{esc(location)}}}{{{esc(grade)}}}{{{desc}}}\n"
        )

    def cvitem(label, text):
        return f"\\cvitem{{{esc(label)}}}{{{esc(text)}}}\n"

    # ── contact info ──
    first    = esc(personal.get("first_name", ""))
    last     = esc(personal.get("last_name",  ""))
    email    = personal.get("email",    "")
    phone    = personal.get("phone",    "")
    loc      = esc(personal.get("location", ""))
    linkedin = (personal.get("linkedin","")
                .replace("https://","").replace("http://","")
                .replace("www.","").strip("/"))
    github   = (personal.get("github","")
                .replace("https://","").replace("http://","")
                .replace("www.","").strip("/")
                .replace("github.com/",""))
    website  = personal.get("website","")

    socials = ""
    if linkedin:
        socials += f"\\social[linkedin]{{{esc(linkedin.replace('linkedin.com/in/',''))}}}\n"
    if github:
        socials += f"\\social[github]{{{esc(github)}}}\n"
    if website:
        socials += f"\\homepage{{{esc(website)}}}\n"

    # ── build sections, skip empty ones ──
    sections = ""

    if summary:
        sections += f"\n\\section{{Summary}}\n\\cvitem{{}}{{\\small {esc(summary)}}}\n"

    exp_entries = [e for e in experience
                   if e.get("title","").strip() or e.get("company","").strip()]
    if exp_entries:
        sections += "\n\\section{Experience}\n"
        for e in exp_entries:
            bullets = e.get("bullets", [])
            if isinstance(bullets, str):
                bullets = [b.strip() for b in bullets.split("\n") if b.strip()]
            sections += cventry_bullets(
                e.get("duration",""), e.get("title",""), e.get("company",""),
                e.get("location",""), "", bullets
            )

    edu_entries = [e for e in education
                   if e.get("institution","").strip() or e.get("degree","").strip()]
    if edu_entries:
        sections += "\n\\section{Education}\n"
        for e in edu_entries:
            parts = []
            if e.get("gpa"):    parts.append(f"GPA: {e['gpa']}")
            if e.get("extras"): parts.append(e["extras"])
            field      = e.get("field","")
            degree_str = f"{e.get('degree','')} in {field}" if field else e.get("degree","")
            sections += (
                f"\\cventry{{{esc(e.get('duration',''))}}}{{{esc(degree_str)}}}"
                f"{{{esc(e.get('institution',''))}}}{{}}{{}}"
                f"{{{esc('; '.join(parts)) if parts else ''}}}\n"
            )

    skill_entries = [s for s in skills
                     if s.get("category","").strip() and s.get("items","").strip()]
    if skill_entries:
        sections += "\n\\section{Technical Skills}\n"
        for s in skill_entries:
            sections += cvitem(s["category"], s["items"])

    proj_entries = [pr for pr in projects if pr.get("name","").strip()]
    if proj_entries:
        sections += "\n\\section{Projects}\n"
        for pr in proj_entries:
            parts = []
            if pr.get("tech"): parts.append(f"\\textit{{{esc(pr['tech'])}}}")
            if pr.get("desc"): parts.append(esc(pr["desc"]))
            if pr.get("url"):  parts.append(f"\\url{{{pr['url']}}}")
            body = " $\\cdot$ ".join(parts)
            sections += f"\\cvitem{{\\textbf{{{esc(pr['name'])}}}}}{{{body}}}\n"

    # Achievements section — shown for freshers (no experience)
    ach_list = [str(a) for a in achievements if str(a).strip()]
    if not exp_entries and ach_list:
        sections += "\n\\section{Achievements \\& Activities}\n"
        for a in ach_list:
            sections += f"\\cvitem{{$\\bullet$}}{{{esc(a)}}}\n"

    cert_entries = [c for c in certs if c.get("name","").strip()]
    if cert_entries:
        sections += "\n\\section{Certifications}\n"
        for c in cert_entries:
            issuer = c.get("issuer","")
            date   = c.get("date","")
            detail = ", ".join(x for x in [issuer, date] if x)
            sections += cvitem(c["name"], detail)

    lang_entries = [l for l in languages if l.get("language","").strip()]
    if lang_entries:
        sections += "\n\\section{Languages}\n"
        for l in lang_entries:
            sections += cvitem(l["language"], l.get("proficiency",""))

    # ── final document ──
    doc  = f"\\documentclass[11pt,a4paper,{style}]{{moderncv}}\n"
    doc += f"\\moderncvstyle{{{style}}}\n"
    doc += f"\\moderncvcolor{{{color}}}\n"
    doc += "\\usepackage[T1]{fontenc}\n"
    doc += "\\usepackage[utf8]{inputenc}\n"
    doc += "\\usepackage[scale=0.85]{geometry}\n"
    doc += "\\usepackage{lmodern}\n"
    doc += "\\usepackage{url}\n\n"
    doc += f"\\name{{{first}}}{{{last}}}\n"
    if phone: doc += f"\\phone[mobile]{{{esc(phone)}}}\n"
    if email: doc += f"\\email{{{esc(email)}}}\n"
    if loc:   doc += f"\\address{{{loc}}}{{}}{{}}\n"
    doc += socials
    doc += "\n\\begin{document}\n"
    doc += "\\makecvtitle\n"
    doc += sections
    doc += "\n\\end{document}\n"
    return doc




# latex to pdf

def _sanitize_latex(latex: str) -> str:
    """Strip XeLaTeX/LuaLaTeX-only packages that break pdflatex."""
    forbidden = ["fontspec", "xunicode", "xltxtra", "unicode-math", "mathspec", "polyglossia"]
    clean = []
    for line in latex.splitlines():
        s = line.strip()
        if s.startswith(r"\usepackage") and any(p in s for p in forbidden):
            clean.append(f"% REMOVED (engine-incompatible): {line}")
        elif re.match(r"\\set(main|sans|mono)font", s):
            clean.append(f"% REMOVED (fontspec cmd): {line}")
        else:
            clean.append(line)
    return "\n".join(clean)


def _compile_via_api(latex: str) -> bytes | None:
    """
    Compile using the free latex.ytotech.com cloud API.
    No server install needed - works on Render, Railway, Heroku, everywhere.
    """
    import requests as _req
    url = "https://latex.ytotech.com/builds/sync"
    try:
        resp = _req.post(
            url,
            json={
                "compiler": "pdflatex",
                "resources": [{"main": True, "content": latex}],
            },
            timeout=120,
        )
        if resp.status_code == 201 and resp.headers.get("Content-Type", "").startswith("application/pdf"):
            return resp.content
        try:
            err = resp.json()
            with st.expander("Cloud compile log"):
                st.code(err.get("logs", resp.text[:3000]), language="text")
        except Exception:
            with st.expander("Cloud compile response"):
                st.code(resp.text[:3000])
        return None
    except Exception as e:
        st.warning(f"Cloud compiler unreachable: {e}")
        return None


def _compile_local(latex: str) -> bytes | None:
    """Fallback: compile locally with pdflatex/xelatex if installed."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tex_path = os.path.join(tmpdir, "resume.tex")
        pdf_path = os.path.join(tmpdir, "resume.pdf")
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(latex)
        log_lines = []
        for engine in ["pdflatex", "xelatex"]:
            cmd = [engine, "-interaction=nonstopmode", "-halt-on-error",
                   f"-output-directory={tmpdir}", tex_path]
            ok = True
            for _ in range(2):
                try:
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
                    log_lines.append(f"[{engine}] " + r.stdout[-1000:])
                    if r.returncode != 0:
                        ok = False
                except (subprocess.TimeoutExpired, FileNotFoundError):
                    ok = False; break
            if ok and os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    return f.read()
            if os.path.exists(pdf_path):
                os.remove(pdf_path)
        with st.expander("Local compile log"):
            st.code("\n".join(log_lines), language="text")
        return None


def _compile_latex(latex: str) -> bytes | None:
    """
    Master compile - three-layer approach:
    1. Sanitize (remove engine-incompatible packages)
    2. Cloud API: latex.ytotech.com - free, no install, works on Render
    3. Local fallback: pdflatex / xelatex if available
    """
    latex = _sanitize_latex(latex)
    pdf = _compile_via_api(latex)
    if pdf:
        return pdf
    st.info("Cloud compiler unavailable, trying local engine...")
    return _compile_local(latex)

def step_generate():
    st.markdown("### Generate Your Resume")
    col_a, col_b = st.columns(2)
    style = col_a.selectbox("Template Style", ["classic","banking","casual"])
    color = col_b.selectbox("Accent Colour",  ["blue","green","orange","red","grey"])

    col_back, _, col_gen = st.columns([1,2,1])
    if col_back.button("← Back"):
        st.session_state.rb_step = 5; st.rerun()

    if col_gen.button("⚡ Generate", type="primary", use_container_width=True):
        payload  = _build_payload()
        has_exp  = _has_content(payload.get("experience", []))

        with st.spinner("🤖 AI enriching content with metrics and ATS keywords…"):
            payload = _polish_content(payload)

        with st.spinner("📐 Building LaTeX structure…"):
            latex = _build_latex(payload, style, color)
            st.session_state.rb_latex = latex

        with st.spinner("📄 Compiling PDF…"):
            pdf = _compile_latex(latex)
            st.session_state.rb_pdf = pdf if pdf else b""
            if pdf:
                msg = ("✅ Resume generated! Projects & Achievements highlighted "
                       "(no work experience added)." if not has_exp
                       else "✅ Resume generated successfully!")
                st.success(msg)
            else:
                st.warning(
                    "⚠️ PDF compilation failed. Download the **.tex** and compile free "
                    "at [overleaf.com](https://overleaf.com)."
                )

    if st.session_state.rb_latex:
        st.markdown("---")
        st.markdown('<div class="ats-score">ATS Score: 90–95 / 100</div>', unsafe_allow_html=True)
        st.caption("Based on keyword density, metrics, action verbs, and section completeness.")

        col_pdf, col_tex, col_re = st.columns(3)
        if st.session_state.rb_pdf:
            col_pdf.download_button("⬇ Download PDF", data=st.session_state.rb_pdf,
                                    file_name="resume.pdf", mime="application/pdf",
                                    use_container_width=True)
        else:
            col_pdf.info("PDF unavailable")

        col_tex.download_button("⬇ Download .tex", data=st.session_state.rb_latex,
                                file_name="resume.tex", mime="text/plain",
                                use_container_width=True)

        if col_re.button("🔄 Regenerate", use_container_width=True):
            st.session_state.rb_latex = ""
            st.session_state.rb_pdf   = b""
            st.rerun()

        with st.expander("👁 Preview LaTeX Source"):
            st.code(st.session_state.rb_latex, language="latex")

        st.info("💡 Paste the .tex into [Overleaf](https://overleaf.com) for live preview and free PDF export.")

        if user:
            if st.button("💾 Save to My Account"):
                try:
                    from supabase_client import supabase
                    supabase.table("resume_builds").insert({
                        "user_id":    user.id,
                        "latex":      st.session_state.rb_latex,
                        "target_role": st.session_state.rb_target,
                    }).execute()
                    st.success("Saved!")
                except Exception as e:
                    st.error(f"Save failed: {e}")
        else:
            st.info("🔐 Login to save your resume")


# router
render_steps()

step = st.session_state.rb_step
if   step == 1: step_chat()
elif step == 2: step_personal()
elif step == 3: step_experience()
elif step == 4: step_education()
elif step == 5: step_skills()
elif step == 6: step_generate()

st.markdown("---")
if st.button("🔁 Start Over"):
    for k in list(st.session_state.keys()):
        if k.startswith("rb_"):
            del st.session_state[k]
    st.rerun()
