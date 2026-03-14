import streamlit as st
import markdown
from crewai import Agent, Task, Crew
from langchain_groq import ChatGroq

# -----------------------------
# LLM SETUP
# -----------------------------

llm = ChatGroq(
    groq_api_key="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",
    model_name="openai/gpt-oss-120b"
)

# -----------------------------
# AGENTS
# -----------------------------

planner = Agent(
    role="Content Planner",
    goal="Plan engaging magazine articles",
    backstory="Expert magazine editor who structures compelling articles.",
    llm=llm
)

writer = Agent(
    role="Magazine Writer",
    goal="Write engaging magazine articles",
    backstory="Professional journalist writing colorful magazine stories.",
    llm=llm
)

# -----------------------------
# TASKS
# -----------------------------

plan = Task(
    description="Create a structured outline for a magazine article about {topic}",
    expected_output="A structured outline with sections",
    agent=planner
)

write = Task(
    description="""
Write a visually engaging MAGAZINE STYLE article about {topic}.

Include:
- Catchy title
- Subheadings
- Bullet points
- One inspirational quote using markdown blockquote (> quote)
- A short introduction paragraph
""",
    expected_output="A magazine-style markdown article",
    agent=writer
)

# -----------------------------
# CREW
# -----------------------------

crew = Crew(
    agents=[planner, writer],
    tasks=[plan, write]
)

# -----------------------------
# STREAMLIT UI
# -----------------------------

st.title("📰 AI Magazine Generator")

topic = st.text_input("Enter a magazine topic")

if st.button("Generate Magazine") and topic:

    with st.spinner("Agents are writing your magazine..."):

        result = crew.kickoff(inputs={"topic": topic})

        # Convert result to markdown → HTML
        article_markdown = str(result)
        article_html = markdown.markdown(article_markdown)

        # Topic image
        image = f"https://source.unsplash.com/1600x900/?{topic}"

        # -----------------------------
        # MAGAZINE HTML
        # -----------------------------

        html = f"""
<!DOCTYPE html>
<html>

<head>
<meta charset="UTF-8">

<style>

body {{
    font-family: Georgia, serif;
    background-color: #fafafa;
    max-width: 1000px;
    margin: auto;
    padding: 40px;
}}

h1 {{
    font-size: 50px;
    text-align: center;
    color: #2c3e50;
}}

h2 {{
    color: #e74c3c;
    border-bottom: 3px solid #e74c3c;
    padding-bottom: 5px;
}}

p {{
    font-size: 18px;
    line-height: 1.8;
}}

blockquote {{
    font-size: 26px;
    font-style: italic;
    color: #444;
    border-left: 6px solid #e74c3c;
    padding-left: 20px;
    margin: 40px 0;
}}

img {{
    width: 100%;
    border-radius: 10px;
    margin: 30px 0;
}}

.article {{
    column-count: 2;
    column-gap: 50px;
}}

ul {{
    font-size: 18px;
}}

</style>

</head>

<body>

<h1>{topic}</h1>

<img src="{image}">

<div class="article">

{article_html}

</div>

</body>

</html>
"""

        # Show inside Streamlit
        st.markdown(html, unsafe_allow_html=True)

        # -----------------------------
        # SAVE HTML
        # -----------------------------

        filename = topic.replace(" ", "_") + ".html"

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html)

        st.success("Magazine generated!")

        st.info(
        """
📌 **How to save as PDF**

1. Download the HTML file  
2. Open it in your browser  
3. Press **Ctrl + P**  
4. Select **Save as PDF**

The magazine layout will stay the same.
        """
        )

        # Download button
        with open(filename, "rb") as file:
            st.download_button(
                label="Download Magazine (HTML)",
                data=file,
                file_name=filename,
                mime="text/html"
            )