import streamlit as st
from chains import Chain
from portfolio import Portfolio
from utils import scrape_website, clean_text

st.set_page_config(page_title="Cold Mail Generator", layout="centered")
st.title("🚀 Cold Mail Generator using LLaMA 3.1")

# Let user choose input method
input_method = st.radio(
    "Choose input method:",
    ["Paste Job Description", "Enter Job URL"]
)

job_text = ""

if input_method == "Enter Job URL":
    job_url = st.text_input("Enter Job URL (Greenhouse or Lever only)")
    if job_url:
        with st.spinner("Scraping website..."):
            data = scrape_website(job_url)
            job_text = clean_text(data)
            if len(job_text) < 100:
                st.error("❌ Could not scrape this URL. Please paste the job description manually instead.")
                st.stop()
            else:
                st.success(f"✅ Scraped {len(job_text)} characters.")
else:
    job_text = st.text_area(
        "Paste the job description here:",
        height=300,
        placeholder="Copy and paste the full job description from any job site..."
    )

if st.button("Generate Email"):
    if not job_text or len(job_text) < 50:
        st.warning("Please provide a job description.")
        st.stop()

    with st.spinner("Extracting job details..."):
        chain = Chain()
        job_json = chain.extract_jobs(job_text)

        if not isinstance(job_json, dict) or not job_json:
            st.error("❌ Job extraction failed.")
            st.stop()

        if not any([job_json.get("role"), job_json.get("skills"), job_json.get("description")]):
            st.error("❌ Could not extract job details. Try pasting a more detailed description.")
            st.stop()

    st.success("✅ Job details extracted!")
    st.json(job_json)

    with st.spinner("Querying portfolio..."):
        portfolio = Portfolio()
        portfolio.load_portfolio()

        skills = job_json.get("skills", [])
        if isinstance(skills, str):
            skills = [skills]
        if not skills:
            skills = [job_json.get("role", "software engineer")]

        links = portfolio.query_links(skills)

    with st.spinner("Writing email..."):
        email = chain.write_mail(job_json, links)

    st.subheader("📧 Generated Email:")
    st.write(email)