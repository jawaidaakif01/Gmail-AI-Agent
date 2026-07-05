import base64
import re
from email.mime.text import MIMEText

from gmail_auth import get_gmail_service
from email_agent import classify_email, draft_reply

MAX_EMAILS = 5

def extract_text(part):
    if part.get("mimeType") == "text/plain" and "data" in part.get("body", {}):
        return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="ignore")
    if part.get("mimeType") == "text/html" and "data" in part.get("body", {}):
        html = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="ignore")
        return re.sub("<[^<]+?>", " ", html)
    for sub in part.get("parts", []):
        text = extract_text(sub)
        if text:
            return text
    return ""


def get_unread_messages(service, max_results = MAX_EMAILS):
    results = service.users().messages().list(
        userId = "me", labelIds=["INBOX", "UNREAD"], maxResults = max_results
    ).execute()
    return results.get("messages", [])


def get_message_content(service, msg_id):
    msg = service.users().messages().get(userId="me", id=msg_id, format="full").execute()
    headers = msg["payload"]["headers"]
    subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(no subject)")
    sender = next((h["value"] for h in headers if h["name"] == "From"), "(unknown sender)")
    body = extract_text(msg["payload"]) or "(could not extract body)"
    return subject, sender, body, msg["threadId"]

def create_draft_reply(service, thread_id, to_addr, subject, reply_text):
    message = MIMEText(reply_text)
    message["to"] = to_addr
    message["subject"] = f"Re: {subject}" if not subject.startswith("Re:") else subject

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    draft_body = {"message": {"raw": raw, "threadId": thread_id}}

    service.users().drafts().create(userId="me", body=draft_body).execute()



def main():
    print("Connecting to Gmail...")
    service = get_gmail_service()

    print("Fetching unread emails...")
    messages = get_unread_messages(service)

    if not messages:
        print("No unread messages found. Nothing to do.")
        return

    print(f"Found {len(messages)} unread emails(s). Processing...\n")
    print("=" * 60)

    for m in messages:
        subject, sender, body, thread_id = get_message_content(service, m["id"])
        label = classify_email(subject, body)

        print(f"From : {sender}")
        print(f"Subject : {subject}")
        print(f"Label : {label}")

        if label in ("URGENT", "NEEDS_REPLY"):
            reply = draft_reply(subject, body)
            create_draft_reply(service, thread_id, sender, subject, reply)
            print(f"Action: Draft reply created in Gmail Drafts")
            print(f"Draft preview:\n{reply}")

        else:
            print("Action: No reply needed, skipped")

        print("=" * 60)

    print("\n Done. Check your Gmail Drafts folder for generated replies.")

if __name__ == "__main__":
    main()