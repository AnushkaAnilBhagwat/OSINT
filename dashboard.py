import streamlit as st
import pandas as pd
from datetime import datetime

from scraper import NAVY_AI_SOURCES, get_article_links, fetch_article_content
from summarizer import summarize


# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Naval AI OSINT Dashboard",
    layout="wide"
)

st.title("⚓ Naval AI OSINT Dashboard")
st.caption("AI-generated intelligence summaries of global naval defense developments")
st.caption(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


# -----------------------------
# Sidebar Controls
# -----------------------------
st.sidebar.header("Settings")
articles_per_source = st.sidebar.slider("Articles per Source", 1, 10, 5)


# -----------------------------
# Fetch Button
# -----------------------------
if st.button("Fetch & Summarize Latest News"):

    all_articles = []
    seen_links = set()

    with st.spinner("Scraping and analyzing articles..."):

        for source_name, source_url in NAVY_AI_SOURCES.items():

            links = get_article_links(source_url, limit=articles_per_source)

            for link in links:

                if link in seen_links:
                    continue
                seen_links.add(link)

                article = fetch_article_content(link)

                if article and article["text"].strip():
                    summary = summarize(article["text"])
                
                    if not summary or len(summary.strip()) < 20:
                        summary = "Summary unavailable for this article."
    
                    print("TEXT LENGTH:", len(article["text"]))
                    print("SUMMARY:", summary)

                    all_articles.append({
                        "source": source_name,
                        "title": article["title"],
                        "url": article["url"],
                        "summary": summary
                    })

    # -----------------------------
    # Display Results
    # -----------------------------
    if all_articles:

        df = pd.DataFrame(all_articles)

        # Sidebar Analytics
        st.sidebar.markdown("### Source Distribution")
        st.sidebar.bar_chart(df["source"].value_counts())

        # -----------------------------
        # Main Display
        # -----------------------------
        for _, row in df.iterrows():

            with st.container():

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.subheader(row["title"])
                    st.write(f"**Source:** {row['source']}")
                    st.write(f"[Read Full Article]({row['url']})")
                    st.info(row["summary"])

                with col2:
                    st.metric("Source", row["source"])

                st.markdown("---")

        # -----------------------------
        # Generate HTML Report
        # -----------------------------
        html_content = f"""
        <html>
        <head>
            <title>Naval AI OSINT Report</title>
            <style>
                body {{font-family: Arial; padding: 20px;}}
                h1 {{color: navy;}}
                h2 {{color: darkred;}}
                .summary {{background: #f4f4f4; padding: 10px; margin-bottom: 20px;}}
            </style>
        </head>
        <body>
        <h1>Naval AI OSINT Report</h1>
        <p>Generated on: {datetime.now()}</p>
        """

        for _, row in df.iterrows():
            html_content += f"""
            <h2>{row['title']}</h2>
            <p><strong>Source:</strong> {row['source']}</p>
            <p><a href="{row['url']}">Read Full Article</a></p>
            <div class="summary">{row['summary']}</div>
            <hr>
            """

        html_content += "</body></html>"

        st.download_button(
            label="Download Full Intelligence Report (HTML)",
            data=html_content,
            file_name="naval_ai_osint_report.html",
            mime="text/html"
        )

    else:
        st.warning("No valid articles found. Try increasing article limit.")
