from transformers import pipeline

def load_classifier():
    # Use a smaller, faster zero-shot classification model
    return pipeline(
        "zero-shot-classification",
        model="typeform/distilbert-base-uncased-mnli",
        device=-1  # Force CPU, avoids meta tensor issue
    )
