import streamlit as st
from supabase_client import supabase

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

st.title("🔐 Login / Signup")

mode = st.radio("Choose", ["Login", "Signup"])

email = st.text_input("Email")
password = st.text_input("Password", type="password")

if mode == "Signup":
    if st.button("Create Account"):
        supabase.auth.sign_up({
            "email": email,
            "password": password
        })
        st.success("Account created! Now login.")
        st.info(
    "📩 We've sent a verification link to your email.\n\n"
    "👉 Please check your inbox (and spam folder) and click the link to activate your account before logging in."
)
        

else:
    if st.button("Login"):
        res = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        if res.user:
            st.session_state.user = res.user
            st.success("Logged in!")

            # Redirect to Home
            st.switch_page("Home.py")
        else:
            st.error("Invalid credentials")