
<div align="center"> <img src="https://img.shields.io/badge/ResuMate-AI%20Resume%20Builder-6366f1?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xNCAySDZhMiAyIDAgMCAwLTIgMnYxNmEyIDIgMCAwIDAgMiAyaDEyYTIgMiAwIDAgMCAyLTJWOGwtNi02em0tMSAxdjVoNWwtNS01ek02IDIwVjRoN3Y1aDV2MTFINnoiLz48L3N2Zz4=" />

# ResuMate 🎯

**AI-powered resume builder & job-tailoring tool -> from paste to PDF in 30 seconds**

[![Live Demo](https://img.shields.io/badge/%F0%9F%9A%80%20Live%20Demo-resumate.onrender.com-6366f1?style=flat-square)](https://resu-mate.onrender.com/) [![Python](https://img.shields.io/badge/Python-3.13+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org/) [![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/) [![Groq](https://img.shields.io/badge/Groq-openai/gpt-F54E00?style=flat-square)](https://groq.com/) [![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](https://claude.ai/chat/LICENSE) [![Stars](https://img.shields.io/github/stars/yuvraj-kumar-dev/ResuMate?style=flat-square&color=fbbf24)](https://github.com/yuvraj-kumar-dev/ResuMate/stargazers)

[**Try it live**](https://resu-mate.onrender.com/) · [**Report a Bug**](https://github.com/yuvraj-kumar-dev/ResuMate/issues) · [**Request a Feature**](https://github.com/yuvraj-kumar-dev/ResuMate/issues) · [**Dev Log**](DEVLOG.md)

[![753shots-so.png](https://i.postimg.cc/c4bvhvBd/753shots-so.png)](https://postimg.cc/Mv1ZKKLL)

</div>

----------

## ✨ What is ResuMate?

ResuMate is a **free, open-source AI resume tool** that does two things really well:

**1. Build a resume from scratch** : Chat with AI, paste your LinkedIn bio or old resume, and get a polished, ATS-optimized PDF in under a minute.

**2. Tailor your resume to any job** : Paste a LinkedIn/job board URL or JD text, and the AI rewrites your resume to perfectly mirror the job's keywords, tone, and requirements : with a before/after diff and ATS score.

No signup required. No paywalls. Just fast, smart resumes.

----------

## 🚀 Features

### 🏗️ AI Resume Builder

-   **Chat-based profile fill** : paste your resume, LinkedIn bio, or describe yourself; AI extracts every detail automatically
-   **6-step guided form** : personal info, experience, education, skills, projects, certifications
-   **AI content polish** : every bullet gets quantified metrics and strong action verbs (`Engineered`, `Scaled`, `Automated`)
-   **ATS optimization** : keyword injection, skills enrichment, role-specific language
-   **LaTeX → PDF** : professional moderncv template, 3 styles, 5 accent colors

### 🎯 JD Tailor

-   **URL or paste** : works with LinkedIn, Indeed, any job board
-   **Full resume rewrite** : summary, all bullets, skills, projects, ALL sections tailored
-   **Before/After diff view** : see exactly what changed and why
-   **ATS score** : estimated 0-100 with matched/missing keyword breakdown
-   **Change log with impact ratings** : HIGH / MEDIUM / LOW impact changes explained

### 📄 Export

-   Download as **PDF** 
-   Download as **.tex** for Overleaf editing
-   3 moderncv templates: `classic`, `banking`, `casual`
-   5 accent colors: blue, green, orange, red, grey

----------

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | [Streamlit](https://streamlit.io) |
| LLM | [Groq](https://groq.com) openai/gpt-oss-120b (tailoring) + openai/gpt-oss-20b (chat) |
| LLM Framework | [LangChain](https://langchain.com) |
| PDF Compilation | [latex.ytotech.com](https://latex.ytotech.com) (cloud) + local pdflatex fallback |
| LaTeX Template | [moderncv](https://ctan.org/pkg/moderncv) |
| Auth & Storage | [Supabase](https://supabase.com) |
| Hosting | [Render](https://render.com) |
----------

## 📊 Why ResuMate?
 
| Feature | ResuMate | Resume.io | Kickresume | Rezi |
|---|---|---|---|---|
| Free PDF export | ✅ | ❌ (paid) | ❌ (paid) | ❌ (paid) |
| JD tailoring | ✅ | ❌ | ❌ | ✅ (paid) |
| Open source | ✅ | ❌ | ❌ | ❌ |
| ATS score | ✅ | ❌ | ❌ | ✅ (paid) |
| Self-hostable | ✅ | ❌ | ❌ | ❌ |
----------

## 📓 Dev Log
 
I kept a log of everything that went wrong, how I fixed them, and why I made some of the choices I did while building this.
 
**[Read the full Dev Log](DEVLOG.md)**

----------

## ⚡ Quick Start

### Prerequisites

-   Python 3.13+
-   A free [Groq API key](https://console.groq.com/) (takes 30 seconds)

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/yuvraj-kumar-dev/ResuMate.git
cd ResuMate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
# Edit .env and add your GROQ_API_KEY

# 4. Run
streamlit run Home.py

```

### Environment Variables

```env
GROQ_API_KEY=your_groq_api_key_here

# Optional — for user accounts & saved resumes
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key

```

----------

## 🤝 Contributing

Contributions are very welcome! Here's how:

```bash
# Fork -> clone -> create branch
git checkout -b feature/your-feature-name

# Make changes, then
git commit -m "feat: add your feature"
git push origin feature/your-feature-name
# Open a Pull Request

```


----------

## 📄 License

MIT License - Free to use, modify, and distribute.

----------

<div align="center">

**If ResuMate helped you land an interview, consider giving it a ⭐**

Made with ❤️ by [Yuvraj Kumar](https://github.com/yuvraj-kumar-dev)

[![GitHub stars](https://img.shields.io/github/stars/yuvraj-kumar-dev/ResuMate?style=social)](https://github.com/yuvraj-kumar-dev/ResuMate)

</div>
