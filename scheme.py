from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from google import genai
from dotenv import load_dotenv
import os
import json

# -----------------------------
# Load API Key
# -----------------------------
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# -----------------------------
# URL
# -----------------------------
URL = "https://www.dahd.gov.in/en/schemes-programmes/lhdcp"

# -----------------------------
# Extract Website Text
# -----------------------------
with sync_playwright() as p:

    browser = p.chromium.launch(headless=True)

    page = browser.new_page()

    page.goto(URL, wait_until="networkidle")

    html = page.content()

    browser.close()

# -----------------------------
# Parse HTML
# -----------------------------
soup = BeautifulSoup(html, "lxml")

for tag in soup(["script", "style", "noscript"]):
    tag.decompose()

text = soup.get_text(separator="\n")

text = "\n".join(
    line.strip()
    for line in text.splitlines()
    if line.strip()
)

print("Website text extracted.")

# -----------------------------
# Gemini Prompt
# -----------------------------
prompt = f"""
You are an AI system that extracts government welfare schemes.

Return ONLY valid JSON.

Schema:

{{
    "scheme_name":"",
    "state":"",
    "department":"",
    "category":"",
    "description":"",
    "eligibility": {{
        "minimum_age": null,
        "maximum_age": null,
        "gender":"",
        "income_limit":"",
        "occupation":"",
        "residency":"",
        "other_conditions":[]
    }},
    "required_documents":[],
    "benefits": {{
        "type":"",
        "amount":"",
        "description":""
    }},
    "application_process":[],
    "official_website":""
}}

Website Content:

{text}
"""

# -----------------------------
# Gemini
# -----------------------------
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt
)

result = response.text.strip()

# Remove Markdown if Gemini adds it
result = result.replace("```json", "")
result = result.replace("```", "")
result = result.strip()

# -----------------------------
# Convert to JSON
# -----------------------------
try:

    data = json.loads(result)

    os.makedirs("output", exist_ok=True)

    filename = data.get("scheme_name", "scheme")
    filename = filename.replace(" ", "_")

    with open(
        f"output/{filename}.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("JSON Saved Successfully!")

except Exception as e:

    print("Error")

    print(e)

    print(result)