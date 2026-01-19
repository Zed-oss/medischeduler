import os
from groq import Groq

# Groq API key - made optional to prevent deployment crashes
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# Only initialize client if API key is available
if GROQ_API_KEY:
    client = Groq(api_key=GROQ_API_KEY)
else:
    client = None
    print("⚠️ WARNING: GROQ_API_KEY not set. AI features will be disabled.")


def get_specialization_from_symptoms(symptoms: str) -> str:
    """
    Analyze symptoms and determine which specialization is needed.
    Returns specialization name.
    """
    if not client:
        return "General Physician"
    
    specialization_prompt = f"""Based on these symptoms: "{symptoms}"

Which medical specialization would be most appropriate? Choose ONE from this list:
- Cardiology (heart problems)
- Dermatology (skin issues)
- Pediatrics (children's health)
- Orthopedics (bones, joints, muscles)
- Gynecology (women's health)
- ENT (ear, nose, throat)
- Neurology (brain, nerves)
- Psychiatry (mental health)
- General Physician (general health, fever, flu)
- Dentistry (teeth, gums)
- Ophthalmology (eyes)
- Urology (urinary system)

Respond with ONLY the specialization name, nothing else."""

    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": specialization_prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=50
        )
        
        specialization = response.choices[0].message.content.strip()
        return specialization
        
    except Exception as e:
        print(f"Error getting specialization: {e}")
        return "General Physician"


def ai_triage_streaming(user_input: str):
    """
    Streaming version using Groq - WITHOUT doctor info in the main response
    """
    if not client:
        yield "⚠️ AI features are currently unavailable. Please contact the administrator to set up the GROQ_API_KEY."
        return
        
    if not user_input.strip():
        yield "Please describe your symptoms."
        return

    prompt = f"""You are a caring medical AI assistant. 

A patient says: "{user_input}"

Provide a helpful assessment with:
- Urgency level (Low/Medium/High)
- What might be happening
- Which type of specialist they should see
- Home care suggestions
- Next steps

Be caring, clear, and professional. Do NOT include specific doctor names."""

    try:
        stream = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=600,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
                
    except Exception as e:
        yield f"Error: {str(e)}"


def ai_triage(user_input: str) -> dict:
    """
    Original version using Groq
    """
    if not user_input.strip():
        return {"error": "No input provided"}

    prompt = f"""You are a professional AI medical assistant. 
A patient says: "{user_input}"

Provide a detailed response with:
- Urgency level
- Assessment
- Recommended doctor type
- Home care
- Next steps

Be clear and caring."""

    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=500
        )

        text = response.choices[0].message.content
        
        return {
            "success": True,
            "response": text
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }