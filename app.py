import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import re

# -----------------------------
# PAGE CONFIG
# -----------------------------

st.set_page_config(
    page_title="AI Candidate Screening Platform",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Candidate Screening Platform")
st.markdown(
    "Upload a candidate dataset, enter a Job Description, "
    "and automatically rank the best candidates."
)

st.divider()

# -----------------------------
# SESSION STATE
# -----------------------------

if "scored_df" not in st.session_state:
    st.session_state.scored_df = None

if "top5" not in st.session_state:
    st.session_state.top5 = None

# -----------------------------
# FILE UPLOADER
# -----------------------------

uploaded_file = st.file_uploader(
    "Upload Candidate Dataset",
    type=["xlsx", "csv"]
)

# -----------------------------
# READ DATASET
# -----------------------------

df = None

if uploaded_file is not None:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)

    else:
        df = pd.read_excel(uploaded_file)

    st.success("Dataset uploaded successfully!")

    st.subheader("Dataset Preview")

    st.dataframe(
        df,
        use_container_width=True
    )

    st.divider()

# -----------------------------
# JOB DESCRIPTION
# -----------------------------

st.subheader("📄 Job Description")

job_description = st.text_area(
    "Paste Job Description Here",
    height=220,
    placeholder="""
Example:

Python
SQL
Power BI
Machine Learning
LLMs
Communication
Teamwork
Git
APIs
Automation
"""
)

# -----------------------------
# KEYWORD EXTRACTION
# -----------------------------

def extract_keywords(text):

    words = re.findall(
        r"[A-Za-z\+\#\.]+",
        text.lower()
    )

    stop_words = {
        "and","or","with","for","the",
        "a","an","of","to","in",
        "is","are","on","using",
        "experience","knowledge",
        "candidate","should","must"
    }

    keywords = []

    for word in words:

        if len(word) > 2 and word not in stop_words:

            keywords.append(word)

    return list(set(keywords))

# -----------------------------
# SKILL MATCH FUNCTION
# -----------------------------

def skill_match(candidate_text, jd_keywords):

    if pd.isna(candidate_text):
        return 0

    candidate_text = str(candidate_text).lower()

    matches = 0

    for skill in jd_keywords:

        if skill in candidate_text:
            matches += 1

    if len(jd_keywords) == 0:
        return 0

    return round(matches / len(jd_keywords) * 100, 2)

# -----------------------------
# EVALUATE BUTTON
# -----------------------------

if st.button("🚀 Evaluate Candidates"):

    if df is None:

        st.error("Please upload a dataset.")

        st.stop()

    scored_df = df.copy()

    jd_keywords = extract_keywords(job_description)

    st.info(
        f"Detected {len(jd_keywords)} keywords from Job Description."
    )

    # -------------------------
    # BASE SCORE
    # -------------------------

    scored_df["Score"] = (
        (scored_df["cgpa"] / 10) * 25
        + (scored_df["test_code"] / 100) * 30
        + (scored_df["test_la"] / 100) * 20
    )

    # -------------------------
    # BONUS : AI PROJECT
    # -------------------------

    scored_df["Score"] += scored_df["best_ai_project"].apply(
        lambda x: 10
        if pd.notna(x) and str(x).strip() != ""
        else 0
    )

    # -------------------------
    # BONUS : RESEARCH
    # -------------------------

    scored_df["Score"] += scored_df["research_work"].apply(
        lambda x: 10
        if pd.notna(x) and str(x).strip() != ""
        else 0
    )

    # -------------------------
    # COMBINE TEXT
    # -------------------------

    scored_df["combined_text"] = (
        scored_df["branch"].fillna("").astype(str)
        + " "
        + scored_df["best_ai_project"].fillna("").astype(str)
        + " "
        + scored_df["research_work"].fillna("").astype(str)
    )

    scored_df["JD Match %"] = scored_df["combined_text"].apply(
        lambda x: skill_match(x, jd_keywords)
    )

    scored_df["Score"] += (
        scored_df["JD Match %"] * 0.15
    )

    scored_df["Score"] = scored_df["Score"].round(2)

    scored_df = scored_df.sort_values(
        by="Score",
        ascending=False
    )

    st.session_state.scored_df = scored_df
    st.session_state.top5 = scored_df.head(5)
        # =====================================================
    # DASHBOARD
    # =====================================================

    st.success("✅ Candidate Evaluation Completed Successfully!")

    total_candidates = len(scored_df)
    highest_score = round(scored_df["Score"].max(), 2)
    average_score = round(scored_df["Score"].mean(), 2)

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "👥 Total Candidates",
        total_candidates
    )

    c2.metric(
        "🏆 Highest Score",
        highest_score
    )

    c3.metric(
        "📈 Average Score",
        average_score
    )

    st.divider()

    # =====================================================
    # FULL RANKING
    # =====================================================

    st.subheader("🏆 Candidate Ranking")

    ranking_columns = [
        "name",
        "college",
        "branch",
        "cgpa",
        "JD Match %",
        "Score"
    ]

    st.dataframe(
        scored_df[ranking_columns],
        use_container_width=True
    )

# =====================================================
# SHOW RESULTS AFTER EVALUATION
# =====================================================

if st.session_state.scored_df is not None:

    scored_df = st.session_state.scored_df
    top5 = st.session_state.top5

    st.divider()

    # =====================================================
    # TOP 5
    # =====================================================

    st.subheader("🥇 Top 5 Recommended Candidates")

    st.dataframe(
        top5[
            [
                "name",
                "college",
                "cgpa",
                "JD Match %",
                "Score"
            ]
        ],
        use_container_width=True
    )

    st.divider()

    # =====================================================
    # BAR CHART
    # =====================================================

    st.subheader("📊 Candidate Score Distribution")

    fig, ax = plt.subplots(figsize=(12,5))

    ax.bar(
        scored_df["name"],
        scored_df["Score"]
    )

    ax.set_xlabel("Candidate")

    ax.set_ylabel("Final Score")

    ax.set_title("Candidate Scores")

    plt.xticks(rotation=45)

    st.pyplot(fig)

    st.divider()

    # =====================================================
    # EXPLAINABLE AI
    # =====================================================

    st.subheader("🤖 Why were these candidates selected?")

    for _, row in top5.iterrows():

        reasons = []

        if row["cgpa"] >= 8.5:
            reasons.append("High CGPA")

        if row["test_code"] >= 80:
            reasons.append("Strong Coding Test")

        if row["test_la"] >= 80:
            reasons.append("Strong Language Aptitude")

        if row["JD Match %"] >= 40:
            reasons.append("Good Job Description Match")

        if pd.notna(row["best_ai_project"]):

            if str(row["best_ai_project"]).strip() != "":
                reasons.append("AI Project")

        if pd.notna(row["research_work"]):

            if str(row["research_work"]).strip() != "":
                reasons.append("Research Experience")

        st.success(
            f"""
### {row['name']}

**Final Score : {row['Score']}**

Reasons:

- {"\n- ".join(reasons)}
"""
        )
            # =====================================================
    # SEARCH & FILTER
    # =====================================================

    st.divider()

    st.subheader("🔍 Search & Filter Candidates")

    search_name = st.text_input(
        "Search Candidate by Name"
    )

    minimum_score = st.slider(
        "Minimum Score",
        min_value=0,
        max_value=100,
        value=0
    )

    filtered_df = scored_df.copy()

    if search_name.strip() != "":
        filtered_df = filtered_df[
            filtered_df["name"].astype(str).str.contains(
                search_name,
                case=False,
                na=False
            )
        ]

    filtered_df = filtered_df[
        filtered_df["Score"] >= minimum_score
    ]

    st.write(f"Showing {len(filtered_df)} candidate(s).")

    st.dataframe(
        filtered_df[
            [
                "name",
                "college",
                "branch",
                "cgpa",
                "JD Match %",
                "Score"
            ]
        ],
        use_container_width=True
    )

    # =====================================================
    # DOWNLOAD CSV
    # =====================================================

    csv = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇ Download Ranked Candidates",
        data=csv,
        file_name="ranked_candidates.csv",
        mime="text/csv"
    )

    st.divider()

    # =====================================================
    # RESUME QUALITY ANALYSIS
    # =====================================================

    st.subheader("📄 Resume Quality Analysis")

    resume_report = []

    for _, row in scored_df.iterrows():

        score = 0

        if row["cgpa"] >= 8:
            score += 20

        if row["test_code"] >= 80:
            score += 20

        if row["test_la"] >= 80:
            score += 20

        if pd.notna(row["best_ai_project"]):
            if str(row["best_ai_project"]).strip() != "":
                score += 20

        if pd.notna(row["research_work"]):
            if str(row["research_work"]).strip() != "":
                score += 20

        if score >= 80:
            quality = "Excellent ⭐⭐⭐⭐⭐"

        elif score >= 60:
            quality = "Good ⭐⭐⭐⭐"

        elif score >= 40:
            quality = "Average ⭐⭐⭐"

        else:
            quality = "Needs Improvement ⭐⭐"

        resume_report.append(quality)

    scored_df["Resume Rating"] = resume_report

    st.dataframe(
        scored_df[
            [
                "name",
                "Resume Rating",
                "Score"
            ]
        ],
        use_container_width=True
    )

    st.divider()

    # =====================================================
    # GITHUB PROFILE CHECK
    # =====================================================

    st.subheader("🐙 GitHub Profile Analysis")

    github_status = []

    github_score = []

    for link in scored_df["github"]:

        if pd.isna(link):

            github_status.append("No GitHub")

            github_score.append(0)

        else:

            link = str(link).strip()

            if link == "":

                github_status.append("No GitHub")

                github_score.append(0)

            elif "github.com" in link.lower():

                github_status.append("GitHub Available")

                github_score.append(10)

            else:

                github_status.append("Invalid Link")

                github_score.append(2)

    scored_df["GitHub Status"] = github_status

    scored_df["GitHub Score"] = github_score

    st.dataframe(
        scored_df[
            [
                "name",
                "GitHub Status",
                "GitHub Score"
            ]
        ],
        use_container_width=True
    )
    