from studio.extract import extract_from_image

image_path = r"C:\Users\user\Downloads\WhatsApp Image 2026-11-17 at 23.57.40.jpeg"

text = extract_from_image(image_path)

print("OCR RESULT:")
print(text)