from datetime import datetime, timedelta, timezone
import random 

def random_ts(hours_back=24):
    delta = timedelta(hours=random.randint(0, hours_back))
    return(datetime.now(timezone.utc)-delta).isoformat()

SUBJECTS_POS = [
    "thanks for the support",
    "Great Experience - Testimonial enclosed",
    "Appreciate your help",
]
SUBJECT_NEG = [
    "issue with the subscription renewal",
    "refund request due to bugs",
    "escalation not able to login",
]

SUBJECT_NUE = [
    "Inquiry about enterprise plan",
    "Scheduling a product demo",
    "Clarification on invoice",
]

BODIES = [
    "Hi team, just writing to say...",
    "Hello, could you please let me know...",
    "Following up regarding our previous conversation...",
]

def fetch_gmail(n=8):
    messages = []
    pools= [SUBJECTS_POS, SUBJECT_NEG, SUBJECT_NUE]                       
    for _ in range(n):
        subject = random.choice(random.choice(pools))
        body = random.choice(BODIES)
        messages.append({
            "id": f"gmail-{random.randint(10000,99999)}",
            "source": "gmail",
            "user": random.choice(["alice@company.com", "bob@client.org", "care@customer.io"]),
            "message": f"{subject} — {body}",
            "timestamp": random_ts(),
            "url": None,
            "avatar": None,

        })
    return messages 

##if __name__ == "__main__":
    msgs = fetch_gmail(5)  # fetch 5 mock emails             ## calls gmail to see script works
    if not msgs:
        print("No messages returned.")
    else:
        for m in msgs:
            print(m)