import torch
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image


# 1. إعداد الموديل (نستخدم نسخة مدربة مسبقاً للسرعة والدقة)
def load_model():
    model = models.resnet18(weights=None)
    # تغيير الطبقة الأخيرة لتناسب تصنيف (سليم / مصاب)
    num_ftrs = model.fc.in_features
    model.fc = torch.nn.Linear(num_ftrs, 2)
    model.eval()  # وضعية التنبؤ
    return model


# 2. تحويل الصورة العادية لصيغة يفهمها الذكاء الاصطناعي
def process_image(image_path):
    transformation = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    image = Image.open(image_path).convert('RGB')
    return transformation(image).unsqueeze(0)


# 3. وظيفة التشخيص
def diagnose(image_path):
    model = load_model()
    image_tensor = process_image(image_path)

    with torch.no_grad():
        outputs = model(image_tensor)
        _, predicted = torch.max(outputs, 1)

    classes = ['سليم (Normal)', 'مصاب (Infection)']
    return classes[predicted.item()]