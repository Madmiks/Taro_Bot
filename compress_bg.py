from PIL import Image
img = Image.open('/home/Taro_bot/tma/images/app_bg.png')
img = img.convert('RGB')
img.save('/home/Taro_bot/tma/images/app_bg.jpg', 'JPEG', quality=75)
