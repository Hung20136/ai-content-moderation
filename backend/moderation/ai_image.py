import torch
import timm
import torchvision.transforms as transforms
from PIL import Image
import os, uuid, json

MODEL_DIR = r'D:\PH\CNM\PJ_CK\image-moderation-model'
MODEL_PATH = os.path.join(MODEL_DIR, 'model.pth')
CONFIG_PATH = os.path.join(MODEL_DIR, 'config.json')

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

_model = None
_config = None

def get_model():
    global _model, _config
    if _model is None:
        print("Đang load image model...")
        with open(CONFIG_PATH) as f:
            _config = json.load(f)

        num_classes = _config['num_classes']

        # Dùng timm thay torchvision
        _model = timm.create_model(
            'efficientnet_b0',
            pretrained=False,
            num_classes=num_classes
        )
        state_dict = torch.load(MODEL_PATH, map_location='cpu', weights_only=False)
        _model.load_state_dict(state_dict)
        _model.eval()
    return _model, _config

def get_transform(input_size=224):
    return transforms.Compose([
        transforms.Resize((input_size, input_size)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

def save_upload(image_bytes: bytes, filename: str) -> str:
    ext = filename.rsplit('.', 1)[-1].lower()
    unique_name = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(UPLOAD_DIR, unique_name)
    with open(path, 'wb') as f:
        f.write(image_bytes)
    return path

def analyze_image(image_path: str) -> dict:
    if not os.path.exists(image_path):
        return {"error": "File không tồn tại"}

    try:
        img = Image.open(image_path).convert('RGB')
    except Exception:
        return {"error": "File không phải ảnh hợp lệ"}

    model, config = get_model()
    labels = config['label_names']
    input_size = config.get('input_size', 224)

    transform = get_transform(input_size)
    tensor = transform(img).unsqueeze(0)

    with torch.no_grad():
        outputs = model(tensor)
        probs = torch.softmax(outputs, dim=1)[0]

    scores = {labels[i]: round(float(probs[i]), 4) for i in range(len(labels))}
    pred_idx = probs.argmax().item()
    label = labels[pred_idx].upper()

    return {
        "label":        label,
        "is_sensitive": label != 'SAFE',
        "safe":         scores.get('safe', 0),
        "nsfw":         scores.get('nsfw', 0),
        "violence":     scores.get('violence', 0),
        "image_size":   f"{img.width}x{img.height}",
        "reason":       f"Phát hiện nội dung {label.lower()}" if label != 'SAFE' else "Ảnh an toàn"
    }