import streamlit as st
import PyPDF2
import io
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


st.set_page_config(page_title="AI RESUME CRITIQUER", page_icon="📑", layout="centered")

st.title("AI RESUME CRITIQUER")
st.markdown("Upload Your Resume And Get AI-powered Feedback!")


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

uploaded_file = st.file_uploader("Upload your resume (PDF or TEXT)", type=["pdf", "txt"])


job_role = st.text_input("Enter the job role you are targeting (optional)")


analyze = st.button("Analyze Resume")


def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    else:
        return uploaded_file.read().decode("utf-8")



if analyze and uploaded_file:
    try:
        file_content = extract_text_from_file(uploaded_file)

        if not file_content.strip():
            st.error("File does not have any content.")
            st.stop()

        prompt = f"""
        Please analyze this resume and provide constructive feedback.
        Focus on the following aspects:
        1. Content clarity and impact
        2. Skills presentation
        3. Experience descriptions
        4. Specific improvements for {job_role if job_role else 'general job applications'}
        
        Resume content:
        {file_content}
        
        Please provide your analysis in a clear, structured format with specific recommendations.
        """

       
        USE_MOCK = False  

        if not OPENAI_API_KEY or USE_MOCK:
            st.warning("⚠️ Using mock AI response (no API key or mock mode enabled).")
            mock_response = """
            ### Resume Analysis

            **Content Clarity:**  
            The resume is well-structured but could benefit from clearer role descriptions.  
            Consider using bullet points that start with strong action verbs.

            **Skills Presentation:**  
            Good mix of technical and soft skills, but group them logically  
            (e.g., “Programming”, “Frameworks”, “Tools”).

            **Experience:**  
            Quantify achievements (e.g., “Improved system performance by 20%”) instead of generic statements.

            **Suggestions:**  
            - Tailor the summary for the Software Engineer role.  
            - Add measurable outcomes where possible.  
            - Ensure consistent formatting across all sections.
            """
            response_text = mock_response

        else:
            
            client = OpenAI(api_key=OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert resume reviewer with years of experience in HR and recruitment."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )

            response_text = response.choices[0].message.content

        
        st.markdown("### 🧾 Analysis Results")
        st.markdown(response_text)

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")

        
        if "insufficient_quota" in str(e).lower():
            st.warning("⚠️ API quota exceeded — showing mock feedback instead.")
            st.markdown("""
            ### Resume Analysis (Mock Data)

            **Content Clarity:**  
            The resume reads well but could include stronger action verbs and measurable outcomes.

            **Skills Presentation:**  
            Group skills under logical categories (Technical, Tools, Soft Skills).

            **Experience:**  
            Use data points where possible (e.g., “Reduced latency by 30%”).

            **Suggestions:**  
            - Add a summary section with a clear target role.  
            - Keep formatting consistent and professional.
            """)

