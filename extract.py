import fitz
import json
import os
from dotenv import load_dotenv
from google import genai

# Load API Key
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# -----------------------
# Read PDF
# -----------------------

doc = fitz.open("rajiv gandhi.pdf")

text = ""

for page in doc:
    text += page.get_text()

doc.close()

# -----------------------
# Prompt
# -----------------------

prompt = f"""
Extract the following government welfare scheme into structured JSON.

Return ONLY valid JSON.

Schema:

{{
  "scheme_name":"",
  "state":"",
  "department":"",
  "category":"",
  "description":"",
  "eligibility":{{
      "minimum_age":null,
      "maximum_age":null,
      "gender":"",
      "income_limit":"",
      "occupation":"",
      "residency":"",
      "other_conditions":[]
  }},
  "required_documents":[],
  "benefits":{{
      "type":"",
      "amount":"",
      "description":""
  }},
  "application_process":[],
  "official_website":""
}}

PDF Text:

{text}
"""

# -----------------------
# Gemini Call
# -----------------------

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
)

result = response.text

# Remove markdown if present
result = result.replace("```json", "").replace("```", "").strip()

# Convert to JSON object
print(result)
data = json.loads(result)

# Save JSON
with open("Widow_Pension.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)

print("JSON file created successfully!")