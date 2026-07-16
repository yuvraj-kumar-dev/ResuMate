# ResuMate

[![753shots-so.png](https://i.postimg.cc/c4bvhvBd/753shots-so.png)](https://postimg.cc/Mv1ZKKLL)

**One-line pitch:** An AI resume tool that roasts your resume like a brutally honest friend, also builds and tailors a full LaTeX resume to a specific job description in one pass.

**Timeframe:** May 2025 – May 2026

**Status:** Live

**Links:** [Repo](https://github.com/yuvraj-kumar-dev/ResuMate) · [Live Demo](https://resu-mate.onrender.com)

---

## Problem / Motivation

I didn't want to build another "upload your resume, get generic feedback" tool. Every resume tool out there sounds like it was written by HR, and none of them actually tell you the truth, that your bullet points are boring, your summary reads like everyone else's, and you're one keyword away from getting filtered out by an ATS before a human ever sees it. ResuMate started as the opposite of that: a resume roaster with an actual personality, "the sass and love of your best friend," that tells you what's wrong with your resume against a real job description instead of handing you a checklist.

That roast tool was the entire app for its first year. The second, more deliberate phase started once ResuMate was already live and I realized the natural next step: don't just tell people their resume is bad, actually build them a good one. Fill in your details, and get back a fully AI-written, high-ATS-score resume as a real compiled PDF - no bouncing to a different tool to actually act on the feedback.

---

## System Design

The app is a Streamlit multipage site. `Home.py` is the entry point and now houses the Resume Builder; everything else - the roast/ATS checker, the JD Tailor, login, and history - lives under `pages/`. Under the hood there are really three moving pieces: an LLM layer (Groq, via `langchain_groq`), a resume-generation pipeline that turns form data into a compiled PDF, and Supabase sitting underneath for auth and saved history.

The generation pipeline is the part I actually had to fight for. Two decisions there are worth calling out on their own:

**The LLM doesn't write LaTeX - it writes words.** My first instinct was to let the model generate the entire `moderncv` document, header to footer. That felt like the "smarter" approach - let the AI make structural decisions, not just fill in blanks. It also broke constantly (more on that below), because an LLM confidently hallucinating LaTeX syntax is a special kind of pain to debug. What I landed on instead: Python owns 100% of the document structure - every `\section`, every `\cventry`, every brace - and the LLM's only job is to write and rewrite the actual content that goes inside it: the summary, the bullets, the project blurbs. The resume you get always compiles. What changes per job is the substance, not the skeleton.

**PDF compilation had to survive Render, not just my laptop.** Render doesn't give you a nice persistent box with a full TeX Live install sitting on it, which meant "just run `pdflatex`" wasn't a real plan for production. What it's running now is a three-layer fallback: sanitize the generated LaTeX to strip anything that would blow up the compiler, send it to a free hosted compiler (`latex.ytotech.com`) as the primary path since it works on Render, Railway, and Heroku with zero setup, and only fall back to a local `pdflatex`/`xelatex` if one happens to be installed. That ordering - cloud-first, local as the fallback - is the reverse of how I built it originally. It only ended up that way because the local-first version kept quietly failing in the deployed environment while working fine on my machine.

A smaller but real decision: the JD Tailor page and the Resume Builder share session state instead of making you fill out your info twice. If you've already built a resume, JD Tailor just picks it up and skips straight to tailoring it for the job you pasted in. The tradeoff is that a lot of the LaTeX-building and compile-pipeline code is duplicated between the two pages rather than shared - which came back to bite me once already (see Challenge 4).

---

## Tech Stack

| Component | Choice | Why |
|---|---|---|
| App framework | Streamlit (multipage: `Home.py` + `pages/`) | Fastest way to ship a real UI without writing a separate frontend. <!-- NEED INPUT: didn't record whether I seriously weighed anything else --> |
| LLM provider | Groq (`llama-3.1-8b-instant` for cheap/fast calls, `llama-3.3-70b-versatile` for the harder JD-tailoring rewrite) via `langchain_groq` | Replaced Hugging Face's `InferenceClient`/`HuggingFaceEndpoint`, which required every user to paste in their own HF token before they could do anything. Groq let me hold one server-side key and get the "just works" experience users actually expect. |
| Resume generation | Python-built `moderncv` LaTeX template, LLM-polished content only | Full-LLM-generated LaTeX kept breaking on syntax the model hallucinated or got wrong for the installed `moderncv` version. Locking the structure in Python and letting the LLM only touch content traded a little creative flexibility for a document that always compiles. |
| PDF compilation | `latex.ytotech.com` cloud API first, local `pdflatex`/`xelatex` as fallback | Built specifically around Render not giving me a persistent TeX install to rely on. |
| PDF parsing (resume upload) | `pdfplumber` | <!-- NEED INPUT: no memory of weighing PyPDF2 or pdfminer directly against this - it just worked, so I kept it --> |
| Auth + storage | Supabase | <!-- NEED INPUT: didn't compare against Firebase/Auth0/rolling my own - picked the one I could stand up fastest --> |
| JD/job page scraping | Plain `requests` + a regex HTML strip, no BeautifulSoup | Kept the JD Tailor page dependency-light for a best-effort scrape rather than a robust one |
| Plain-text PDF export (roast reports) | `fpdf` | Only used for the roast/ATS-checker's downloadable report - separate, simpler pipeline than the LaTeX one powering the Builder and Tailor |

---

## Challenges & How I Solved Them

### Challenge 1: `fontspec` fatal error
- **What went wrong:** With the LLM writing the full LaTeX document, it occasionally reached for `\usepackage{fontspec}` - a package that only exists for XeLaTeX/LuaLaTeX. Under `pdflatex` that's not a warning, it's a hard stop: `Fatal Package fontspec Error: ... You must change your typesetting engine to xelatex or lualatex`.
- **How I diagnosed it:** The compiler log was blunt about it - named the exact package, exact line.
- **How I fixed it:** Two things, not one. First, the prompt now explicitly bans `fontspec`, `xunicode`, `xltxtra`, and `\setmainfont`, and demands `pdflatex`-safe packages instead. Second, and more importantly, I added a `_sanitize_latex()` pass that strips those packages out of whatever the LLM generates before it ever reaches the compiler - because a prompt instruction is a suggestion, not a guarantee.

### Challenge 2: let the llm write latex was not a great idea
- **What went wrong:** Fixed the fontspec issue, compiled again, got a new wall of errors: undefined `\@firstname`/`\@lastname`, undefined `\linkedin`/`\github`, and a mysterious "too many closing braces" somewhere inside a `\cventry`.
- **How I diagnosed it:** The first screenful of the log was just `xcolor.sty` loading noise, which sent me chasing the wrong thing for a bit. The real cause was buried about 100 lines further down: the installed `moderncv` (v2.5.1) had renamed `\firstname`/`\lastname` to a combined `\name{}{}`, dropped `\linkedin`/`\github` entirely in favor of `\social[linkedin]{}`/`\social[github]{}`, and unescaped special characters in people's job titles and company names were quietly breaking the brace-matching in `\cventry`.
- **How I fixed it:** This is the bug that actually killed the "let the LLM write the LaTeX" approach for good. Chasing a moving target of moderncv syntax the model was never trained on wasn't sustainable. I rewrote the generator so Python owns every command exactly as v2.5.1 expects it, and added a proper `_latex_escape()` that runs on every piece of text - user-typed or LLM-written - before it gets anywhere near a LaTeX brace.

### Challenge 3: empty sections and lifeless bullets
- **What went wrong:** Two problems showed up once real, messy human data started going through the template. First, anyone without work experience - students, freshers - still got a big empty "Experience" heading with nothing under it. Second, the AI's rewritten bullets were often flat: "worked on backend," no numbers, nothing an ATS or a recruiter would actually notice.
- **How I diagnosed it:** I generated a few resumes for sparse/fresher-style input and looked at what came out. It was obviously wrong the moment I saw it.
- **How I fixed it:** Every section in `_build_latex()` now gets built from a pre-filtered list - if there's nothing real in it, the `\section{}` header never gets written at all, so there's no such thing as a blank heading anymore. For the content itself, I rewrote the polishing prompt to demand a quantified result on every single bullet (inferring a believable metric if the user genuinely gave none), added a fresher-specific branch that writes project and achievement bullets instead of inventing fake jobs, and had it enrich the skills list with tools that are plausibly implied by whatever stack the person already listed.

---

## Outcomes / Metrics

Honestly, this is the section I have the least to show for right now. No formal benchmarks, before/after ATS comparisons, or usage numbers exist yet - I haven't run the kind of structured testing that would let me put a real figure here without it just being a guess dressed up as data.

One honest data point in the meantime: the Resume Builder's "ATS Score: 90–95/100" badge (`Home.py`, `step_generate()`) is currently a hardcoded string, not a computed one - it shows the same range regardless of what's actually in the resume. JD Tailor is different; it gets a genuine per-resume `ats_score` back from the model's JSON response, so that side at least reflects something real.

What I actually want to do next: run a batch of real resumes through the roast/ATS checker and the Builder/Tailor, capture a genuine before-and-after ATS score for each against real job descriptions, and see whether the "tailored" output measurably scores higher - not just reads better. Until that testing happens, I'd rather leave this section honestly thin than make up a number that sounds credible.

---

## What I'd Improve Next

- Make the Resume Builder's ATS score real, matching what JD Tailor already does with a genuine LLM-computed score instead of a static badge.
- Actually lean into the roast personality as the differentiator instead of competing on "AI resume builder" features alone - that space is crowded (Enhancv, Kickresume, Resume.io, Rezi, Teal all do some version of this already), and the honest-friend tone plus fast job-specific tailoring are the things that actually feel different here.

---

## Notes / Misc

The before/after diff view in JD Tailor is just Python's stdlib `difflib.SequenceMatcher` pointed at the plain-text resume summary - no custom diffing logic, no extra dependency. Sometimes the boring standard-library answer is the right one.

If there's one real takeaway from building this: don't let an LLM generate anything that has to satisfy a strict downstream parser or compiler. LaTeX was the version of that problem I hit, but the same applies to generated SQL, config files, or code - let the model produce the content, and keep the syntax in your own hands.
