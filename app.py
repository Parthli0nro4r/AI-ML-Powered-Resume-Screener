import streamlit as st
import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from collections import Counter
import base64
from utils.screener import screen_resumes

UPLOAD_FOLDER = "temp_uploads"

st.set_page_config(page_title="AI Resume Screener", layout="wide", page_icon="🤖")
st.title("🤖 AI-Powered Resume Screener")
st.markdown("Upload a **job description** and one or more **resumes** to analyze them automatically.")

job_desc = st.text_area("Paste the Job Description:", height=200)
uploaded_files = st.file_uploader("Upload Resumes (PDF or DOCX)", type=["pdf", "docx"], accept_multiple_files=True)

results = []

if st.button("Process Resumes"):
    if not job_desc.strip():
        st.warning("Please enter a job description.")
    elif not uploaded_files:
        st.warning("Please upload at least one resume.")
    else:
        shutil.rmtree(UPLOAD_FOLDER, ignore_errors=True)
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        for file in uploaded_files:
            with open(os.path.join(UPLOAD_FOLDER, file.name), "wb") as f:
                f.write(file.getbuffer())

        # Run your custom processing function (without scores)
        processed = screen_resumes(job_desc, UPLOAD_FOLDER)

        # Expected: screen_resumes returns list of filenames or dicts with matched skills
        results = [{"Filename": fname, "Matched Skills": []} for fname in processed]

        st.success("Resumes processed successfully!")
        st.markdown("### 📄 Processed Files:")

        for i, res in enumerate(results, 1):
            st.write(f"**{i}. {res['Filename']}**")

        if results:
            df = pd.DataFrame(results)

            st.subheader("📥 Download Results")
            st.download_button(
                label="📥 Download CSV",
                data=df.to_csv(index=False),
                file_name="resume_results.csv",
                mime="text/csv"
            )

            # Optional analytics if you later extract skills
            all_skills = [skill for sublist in df["Matched Skills"] for skill in sublist]
            top_skills = Counter(all_skills).most_common(5)
            skill_df = pd.DataFrame(top_skills, columns=["Skill", "Count"])

            if not skill_df.empty:
                fig, ax = plt.subplots()
                sns.barplot(data=skill_df, x="Skill", y="Count", ax=ax)
                ax.set_title("Top 5 Matched Skills")
                ax.set_xlabel("Skill")
                ax.set_ylabel("Frequency")
                st.pyplot(fig, clear_figure=True)

            st.header("📂 Resume Downloads")
            for res in results:
                filename = res["Filename"]
                skills = res["Matched Skills"]
                file_path = os.path.join(UPLOAD_FOLDER, filename)

                with open(file_path, "rb") as f:
                    file_bytes = f.read()

                st.markdown(f"**{filename}**")
                st.download_button(
                    label=f"📥 Download {filename}",
                    data=file_bytes,
                    file_name=filename
                )
                st.markdown("---")
