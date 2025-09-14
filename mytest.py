import re
import requests
from requests.auth import HTTPBasicAuth
import openai

# ---------------------------
# Configuration
# ---------------------------
JIRA_URL = "https://localcodejira.atlassian.net/rest/api/3/issue/SCRUM-2"
EMAIL = "minelonesomestranger123@gmail.com"
API_TOKEN = "ATATT3xFfGF0WsGeE9Hmo_vy6yWac2SuVg0jOiK5U8dbykrP6rKuIMehoByYSJ8N3z8cDr2BAOjdgjHMuCSnxAreFeEeZRvV2X_kTXh0grcWxBi1SR2xGlh0G9Y6ZPquuJ6VJWR2XfMWocTtsXYYVlTTLRO2G2TovG-ovuqRlc0etGXNQ7oaRUc=3E19A183"

OPENAI_API_KEY = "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"
GENERATED_TEST_FILE = 'generated_test.spec.ts'

def extract_text_from_adf(node):
    text = ''
    if isinstance(node, dict):
        if node.get('type') == 'text' and 'text' in node:
            text += node['text']
        elif 'content' in node:
            for child in node['content']:
                text += extract_text_from_adf(child) + ' '
    elif isinstance(node, list):
        for item in node:
            text += extract_text_from_adf(item) + ' '
    return text.strip()

# Step 1: Get Jira Ticket Description
response = requests.get(
    JIRA_URL,
    auth=HTTPBasicAuth(EMAIL, API_TOKEN),
    headers={"Accept": "application/json"}
)

if response.status_code != 200:
    print(f"❌ Failed to get Jira issue: {response.status_code} {response.text}")
    exit(1)

issue_data = response.json()
description_field = issue_data['fields'].get('description')

if isinstance(description_field, str):
    description = description_field
elif isinstance(description_field, dict) and description_field.get('type') == 'doc':
    description = extract_text_from_adf(description_field)
else:
    description = '[No description available]'

print(f"\n✅ Jira Ticket Description:\n{description}\n")

# Step 2: Structure Description
structured_description = re.sub(
    r'\s*(Navigate|Use|In the search results|Verify|Check|Click|Ensure)\s',
    r'\n\1 ',
    description,
    flags=re.IGNORECASE
).strip()

print(f"\n📄 Structured Description Sent to OpenAI:\n{structured_description}\n")

# Step 3: Call OpenAI API
openai.api_key = OPENAI_API_KEY

response = openai.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": "You are a test automation engineer."},
        {"role": "user", "content": f"Convert the following Jira ticket description into a structured Playwright test case:\n\n{structured_description}"}
    ],
    temperature=0
)


generated_test_case = response.choices[0].message.content

# Save generated test case
with open(GENERATED_TEST_FILE, 'w', encoding='utf-8') as file:
    file.write(generated_test_case)

print(f"\n✅ Test case generated successfully at: {GENERATED_TEST_FILE}")
