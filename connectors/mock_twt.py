from datetime import datetime, timedelta, timezone 
import random 

def random_rs(minutes_back=240): #helps in generating a random time for the message
    delta = timedelta(minutes=random.randint(0,minutes_back))
    return(datetime.now(timezone.utc) - delta).isoformat()

TEMPLATES_POS =[                                           #positive comment example 
     "Loved your latest post — keep it up!",
    "This update is fantastic 🎉",
    "Great job! Super insightful thread.",
    "The app feels smoother today — awesome work!",
]

TEMPLATES_NEG = [                                           #negative comment example 
     "Not impressed with the new feature.",
    "This broke my workflow... please fix.",
    "Kinda disappointed. Expected better results.",
    "Why is it crashing after the update?",


]

TEMPLATES_NEU=[                                              #neutral comment
     "Is there an ETA for the next release?",
    "Any docs for the API rate limits?",
    "Can you share pricing details?",
    "Following up on my earlier question.",
]

def fetch_mock_twt_messages(n=8):                                         #random commment generator 
    messages = []
    pool = []
    pool.extend([(txt, "pos") for txt in TEMPLATES_POS])
    pool.extend([(txt, "neg") for txt in TEMPLATES_NEG])
    pool.extend([(txt, "nee") for txt in TEMPLATES_NEU])

 
    for _ in range(n):
        text, _kind = random.choice(pool)                                                     
        messages.append({                                                 #uses this format for a random message 
             "id": f"twitter - {random.randint(10000,99999)}",
            "source": "Twitter",
            "user": random.choice(["Tech_guru", "Product_fan", "qa_tester", "dev_rel"]),
            "message": text,
            "timestamp": random_rs(),
            "url": "https://twitter.com/",
            "avatar": None,
        
         })
    
  
     
    return messages

#if __name__ == "__main__":
    messages = fetch_mock_twt_messages()  # call the function that generates Twitter messages
    print(messages)

 