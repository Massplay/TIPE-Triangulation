# -*- coding: utf-8 -*-
"""
Created on Fri Nov 24 14:44:17 2023

@author: maceo
"""
'''
import matplotlib.image as img
import matplotlib.pyplot as plt
import numpy as np
import os
from PIL import Image
import cv2


img = Image.open("balle (1).jpg")
image1 = np.array(img)
print(image1)
for i in range(len(image1)):
    for l in range(len(image1[i])):
        for k in range(len(image1[i][l])):
                       image1[i][l][k] = 0
print(image1)

img = Image.fromarray(image1, 'RGB')  ## passer d'un tableau array en image
img.show()

import numpy as np
import cv2
import matplotlib.image as img
import matplotlib.pyplot as plt
import numpy as np
import os
from PIL import Image
import cv2 


def changementfond(couleur, image):
    image_copy = np.copy(image)
    print(image_copy)
    print(len(image_copy))
    r, g, b = couleur
    for i in range(len(image_copy)-1):
        for k in range(len(image[0])-1):
            if 100 < image_copy[i][k][0] < 170 and 100 < image_copy[i][k][1] < 160 and 0 < image_copy[i][k][2] < 1020:
                pass
            else:
                image_copy[i][k][0] = r
                image_copy[i][k][1] = g
                image_copy[i][k][2] = b
    return image_copy


im1 = np.array(Image.open("Image_Mathis_1.jpg"))
#print(im1)
cv2.imwrite('image_resulatat.jpg', changementfond((255,0,0), im1))

'''


from PIL import Image
    


img = Image.open('D:/PrépaTSI/2eme annee/TIPE/Zone de TEST/resultat.jpg')
img_resized = img.resize((img.width // 2, img.height // 2))
img_resized.save("image_compressed.jpg", quality=50)


























