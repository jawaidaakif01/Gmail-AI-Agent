import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model = 'gemini-3.5-flash',
    temperature = 0,
    google_api_key=os.environ.get("GEMINI_API_KEY")
)

classify_prompt = ChatPromptTemplate.from_messages([
    ("system", 
    "You are an email triage assistant, Classify the given email into "
    "EXACTLY ONE of these labels, and reply with only the label, nothing else:\n"
    "URGENT - needs action or response within the day\n"
    "NEEDS_REPLY - expects a response but isn't time-critical\n"
    "FYI - informational, no reply needed\n"
    "SPAM_PROMO - promotional, spam, or automated newsletter"),
    ("human", "Subject : {subject}\n\nBody:\n{body}"),
])

classify_chain = classify_prompt | llm | StrOutputParser()

def classify_email(subject: str, body: str) -> str:
    label = classify_chain.invoke({"subject": subject, "body": body}).strip()
    valid_labels = {"URGENT", "NEEDS_REPLY", "FYI", "SPAM_PROMO"}
    return label if label in valid_labels else "NEEDS_REPLY"


draft_prompt = ChatPromptTemplate.from_messages([
    ("system",
    "You write short, professional, friendly email replies on behalf of "
    "the user. Keep it under 100 words. Do not invent facts, meetings, or "
    "commitments - keep it generic enought to be safe as a starting draft "
    "the user will review and edit before sending. Sign off with 'Best,' "
    "and leave the name blank for the user to fill in."),
    ("human", "Original email:\nSubject: {subject}\n\nBody:\n{body}\n\n"
    "Write a draft reply")
])

draft_chain = draft_prompt | llm | StrOutputParser()

def draft_reply(subject: str, body: str) -> str:
    return draft_chain.invoke({"subject" : subject, "body": body}).strip()