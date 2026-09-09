# -*- coding: utf-8 -*-
"""
Created on Fri Dec 15 14:35:23 2023

@author: maceo
"""




import matplotlib.image as img
import matplotlib.pyplot as plt
import numpy as np
import os
from PIL import Image
import cv2 



image = Image.open('D:/PrépaTSI/2eme annee/TIPE/Identification balle/resultat.jpg')
im1 = np.array(image)  

image_modif = im1.copy
largeur, hauteur = len(image_modif), len(image_modif[0])
for y in range(len(image_modif)):
    for x in range(len(image_modif[0])):
        compteur = 0
        for i in range(-1, 2):    # commence a -1 et finis 1
            for j in range(-1, 2):
                # Vérifier que les coordonnées sont dans les limites de l'image
                if 0 <= x + i < largeur and 0 <= y + j < hauteur:
                    if image_modif[y+j][x+i] == 0:
                        compteur += 1
        if compteur != 9:
            image_modif[y][x] = 255


                                                                                                #                   
                                                                                                                        #  Attention bien mettre des / dans ce sens

cv2.imwrite('image avec seulement groupes de noir', image_modif)


