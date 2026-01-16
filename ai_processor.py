from google import genai
from google.genai import types
import json, tempfile, os, time

# Initialize with the correct 2026 SDK client
client = genai.Client(api_key="AIzaSyBUuoBc99a4_lf8iffY0DLs4Bri0gwK8jQ")

def process_ai_analysis(marks_pdf, question_pdf=None):
    model_id = "gemini-2.0-flash-lite" 
    files_to_send = []
    
    try:
        for pdf in filter(None, [marks_pdf, question_pdf]):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(pdf.getvalue())
                tmp_path = tmp.name
            uploaded_file = client.files.upload(file=tmp_path)
            while uploaded_file.state == "PROCESSING":
                time.sleep(1)
                uploaded_file = client.files.get(name=uploaded_file.name)
            files_to_send.append(uploaded_file)
            os.remove(tmp_path)

        # Enhanced Prompt to cover Mode 1 and Mode 2 features
        prompt = """
        Analyze the document(s). Return ONLY a JSON object.
        - Mode 1 (1 PDF): Extract 'marks' (dict), 'percentage', 'strong_subjects', 'weak_subjects'.
        - Mode 2 (2 PDFs): Also extract 'q_marks' (question-wise), 'mistake_type' (Calculation/Formula/Concept), 
          'weak_topics', and 'improvement_suggestions'.
        JSON structure: {"students": [{"name": "NAME", "marks": {}, "percentage": 0, "strong_subjects":[], "weak_subjects":[], "q_marks":{}, "mistake_type":"", "weak_topics":[], "suggestions":""}]}
        """

        response = client.models.generate_content(
            model=model_id,
            contents=[prompt] + files_to_send,
            config=types.GenerateContentConfig(response_mime_type='application/json')
        )
        
        for f in files_to_send: client.files.delete(name=f.name)
        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e)}