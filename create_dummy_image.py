from PIL import Image, ImageDraw, ImageFont

def create_dummy_image():
    img = Image.new('RGB', (512, 512), color = (73, 109, 137))
    d = ImageDraw.Draw(img)
    d.text((10,10), "Hello World", fill=(255, 255, 0))
    img.save('test_image.jpg')

if __name__ == "__main__":
    create_dummy_image()
