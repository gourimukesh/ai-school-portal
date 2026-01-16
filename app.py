import streamlit as st
import pandas as pd
import os
from ai_processor import process_ai_analysis

st.set_page_config(page_title="AI School Portal 2026", layout="wide")

# Persistent data storage
if "ai_results" not in st.session_state: st.session_state.ai_results = None

st.sidebar.title("School Management")
view = st.sidebar.radio("Navigation", ["Teacher View", " Student View"])

# --- TEACHER VIEW ---
if view == "Teacher View":
    st.title("Teacher Dashboard")
    tab_m1, tab_m2, tab_notes = st.tabs(["Mode 1: Class Overview", "Mode 2: Deep Analysis", "Shared Notes"])

    with tab_m1:
        st.subheader("General Marksheet Analysis")
        f_marks = st.file_uploader("Upload Student Marks (PDF)", type="pdf", key="m1_up")
        if st.button("Generate Mode 1 Report") and f_marks:
            with st.spinner("AI analyzing class performance..."):
                st.session_state.ai_results = process_ai_analysis(f_marks)
        
        if st.session_state.ai_results:
            data = st.session_state.ai_results['students']
            df = pd.DataFrame(data)
            col1, col2 = st.columns(2)
            col1.metric("Class Average (%)", f"{df['percentage'].mean():.2f}%")
            col2.bar_chart(df.set_index('name')['percentage'])
            st.write("**Student Overview:**")
            st.dataframe(df[['name', 'percentage', 'strong_subjects', 'weak_subjects']])

    with tab_m2:
        st.subheader("Question-wise & Topic Analysis")
        col_a, col_b = st.columns(2)
        q_marks = col_a.file_uploader("Question-wise Marks PDF", type="pdf")
        q_paper = col_b.file_uploader("Question Paper PDF", type="pdf")
        
        if st.button("Run Deep Analysis") and q_marks and q_paper:
            with st.spinner("Analyzing mistakes and topics..."):
                st.session_state.ai_results = process_ai_analysis(q_marks, q_paper)

        if st.session_state.ai_results and "q_marks" in st.session_state.ai_results['students'][0]:
            st.success("Deep Analysis Complete!")
            # Logic for Topic-wise performance can be derived from the AI's 'weak_topics' data
            st.info("AI Insight: Most common mistake - " + st.session_state.ai_results['students'][0].get('mistake_type', 'N/A'))

    with tab_notes:
        st.subheader("Upload Notes for Students")
        note_file = st.file_uploader("Choose a file to share")
        if note_file and st.button("Publish to Student Dashboard"):
            if not os.path.exists("uploads"): os.makedirs("uploads")
            with open(f"uploads/{note_file.name}", "wb") as f: f.write(note_file.getbuffer())
            st.success(f"Published: {note_file.name}")

# --- STUDENT VIEW ---
elif view == "👨‍🎓 Student View":
    st.title("Student Personal Portal")
    if not st.session_state.ai_results:
        st.warning("Teacher has not uploaded any results yet.")
    else:
        names = [s['name'] for s in st.session_state.ai_results['students']]
        selected = st.selectbox("Select Your Name:", ["-- Select --"] + names)

        if selected != "-- Select --":
            student_data = next(s for s in st.session_state.ai_results['students'] if s['name'] == selected)
            s_tab1, s_tab2, s_tab3 = st.tabs([" My Performance", "Deep Feedback", "Notes & Files"])

            with s_tab1:
                st.metric("Your Percentage", f"{student_data['percentage']}%")
                st.write("**Subject-wise Marks:**")
                st.bar_chart(pd.Series(student_data['marks']))
                st.write(f"🌟 **Strong Areas:** {', '.join(student_data['strong_subjects'])}")
                st.write(f"⚠️ **Focus Areas:** {', '.join(student_data['weak_subjects'])}")

            with s_tab2:
                if "q_marks" in student_data:
                    st.subheader("Question-wise Breakdown")
                    st.table(pd.DataFrame(student_data['q_marks'].items(), columns=["Question", "Score"]))
                    st.error(f"**Lost marks due to:** {student_data.get('mistake_type', 'N/A')}")
                    st.info(f"**Improvement Plan:** {student_data.get('suggestions', 'Keep practicing!')}")
                else:
                    st.info("No question-level analysis available. Ask your teacher to upload Mode 2 data.")

            with s_tab3:
                st.subheader("Classroom Materials")
                if os.path.exists("uploads"):
                    for file in os.listdir("uploads"):
                        with open(f"uploads/{file}", "rb") as f:
                            st.download_button(f"Download {file}", f, file_name=file)
                else:
                    st.write("No notes uploaded yet.")