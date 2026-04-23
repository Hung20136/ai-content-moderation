import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_PATH = r'D:\PH\CNM\PJ_CK\text-moderation-model'
LABELS = ['safe', 'toxic', 'hate']

_tokenizer = None
_model = None

def get_model():
    global _tokenizer, _model
    if _model is None:
        print("Đang load text model...")
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
        _model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
        _model.eval()
    return _tokenizer, _model

def analyze_text(text: str) -> dict:
    if not text or len(text.strip()) == 0:
        return {"error": "Text rỗng"}

    text = text[:512]
    tokenizer, model = get_model()

    inputs = tokenizer(
        text,
        return_tensors='pt',
        truncation=True,
        max_length=512,
        padding=True
    )

    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)[0]

    scores = {LABELS[i]: round(float(probs[i]), 4) for i in range(len(LABELS))}
    pred_idx = probs.argmax().item()
    label = LABELS[pred_idx].upper()

    return {
        "label":      label,
        "is_toxic":   label != 'SAFE',
        "safe":       scores['safe'],
        "toxic":      scores['toxic'],
        "hate":       scores['hate'],
        "toxicity":   round(1 - scores['safe'], 4),
        "input_text": text,
        "reason":     f"Phát hiện nội dung {label.lower()}" if label != 'SAFE' else "Nội dung an toàn"
    }