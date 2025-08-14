from functools import lru_cache

try:
    from transformers import pipeline 
except Exception:
    pipeline = None

@lru_cache(maxsize=1)
def get_pipeline():
    if pipeline is None:
        raise RuntimeError("transformers not available")
    return pipeline("sentiment-analysis")

def analyse_senti(text: str) -> dict:
    # Returns: {'model_label': 'POSITIVE'|'NEGATIVE', 'score': float}
    try:
        nlp = get_pipeline()
        res = nlp(text)[0]
        return {"model_label": res["label"].upper(), "score": float(res["score"])}
    except:
        # More balanced sentiment analysis
        positive_words = ['great', 'thanks', 'appreciate', 'excellent', 'wonderful', 'fantastic', 'love']
        negative_words = ['issue', 'bug', 'problem', 'refund', 'escalation', 'broken', 'crash', 'fix']
        neutral_words = ['inquiry', 'question', 'eta', 'docs', 'pricing', 'demo', 'clarification', 'scheduling']
        
        text_lower = text.lower()
        
        # Count word occurrences
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        neu_count = sum(1 for word in neutral_words if word in text_lower)
        
        # Debug: Print what we found (remove this later)
        # print(f"Text: '{text[:50]}...' | Pos: {pos_count}, Neg: {neg_count}, Neu: {neu_count}")
        
        # Force some messages to be neutral with low scores
        if neu_count > 0 or (pos_count == 0 and neg_count == 0):
            return {"model_label": "NEUTRAL", "score": 0.3}  # Very low score = guaranteed neutral
        
        # Strong sentiment detection
        elif pos_count > neg_count:
            return {"model_label": "POSITIVE", "score": 0.8}
        elif neg_count > pos_count:
            return {"model_label": "NEGATIVE", "score": 0.8}
        else:
            # Fallback to neutral for unclear cases
            return {"model_label": "NEUTRAL", "score": 0.4}

def final_label(model_label: str, score: float, neutral_threshold: float = 0.6) -> str:
    # If score is below threshold, force neutral regardless of model prediction
    if score <= neutral_threshold:
        return "NEUTRAL"
    
    # Only if score is high enough, use the model's prediction
    if model_label == "POSITIVE":
        return "POSITIVE"
    elif model_label == "NEGATIVE": 
        return "NEGATIVE"
    else:
        return "NEUTRAL"