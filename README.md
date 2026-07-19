# Email Auto-Triage & Draft-Reply Agent

A LangChain-powered agent that reads your unread Gmail, classifies each
email (URGENT / NEEDS_REPLY / FYI / SPAM_PROMO), and auto-drafts replies
for the ones that need one — saved straight into your Gmail Drafts folder
for you to review and send.

## Why this project
- Automates a real, repetitive task (email triage)
- Uses an LLM agent for both classification and generation
- Safe by design: drafts are created, never auto-sent

## Setup (15-20 min)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get Gmail API credentials
1. Go to https://console.cloud.google.com/
2. Create a new project (any name, e.g. "email-agent")
3. Go to **APIs & Services > Library**, search "Gmail API", click **Enable**
4. Go to **APIs & Services > OAuth consent screen**
   - Choose "External", fill in app name + your email, save
   - Add your own Gmail address under "Test users"
5. Go to **APIs & Services > Credentials > Create Credentials > OAuth client ID**
   - Application type: **Desktop app**
   - Download the JSON file, rename it to `credentials.json`,
     place it in this project folder

### 3. Get a Gemini API key
Set it as an environment variable:
```bash
export GEMINI_API_KEY="your-key-here"
```
(Get one at https://aistudio.google.com/api-keys if you don't have one — or swap
`ChatGoogleGenerativeAI` in `email_agent.py` for `ChatOpenAI` if you'd rather use
an OpenAI key.)

### 4. Run it
```bash
python main.py
```
First run opens a browser window — log in with the same Google account
you added as a test user, and approve the permissions. After that, it
runs automatically using the saved `token.json`.

## What to say in your video
- **Problem**: Manually triaging and replying to routine emails is repetitive
- **Approach**: Gmail API for read/draft access + LangChain agent with two
  chains (classify, then draft) built on Claude
- **Solution**: Walk through a live run — show the terminal log classifying
  a few emails and creating drafts, then show the Drafts folder in Gmail
- **Tools used**: LangChain, Claude API, Gmail API, Python
- **What you learned**: OAuth flow, prompt design for reliable structured
  outputs (forcing one of 4 labels), keeping AI-generated content safe
  (drafts not auto-sent)
- **Future improvements**: auto-send for low-risk categories, Slack/WhatsApp
  notification for URGENT emails, learning user's tone from sent mail history,
  multi-label classification, RAG over past replies for more personalized drafts

## Safety note
This only ever *drafts* replies — it never sends emails automatically.
That's intentional: it makes the demo safe to run on a real inbox and
gives you a natural place to talk about responsible AI design in your video.
