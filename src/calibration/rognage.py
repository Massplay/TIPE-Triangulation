# -*- coding: utf-8 -*-
"""
Created on Fri Apr  5 14:43:01 2024

@author: maceo
"""
import numpy as np
import pickle
import cv2 as cv
import glob

import cv2
import os
import glob

# Spécifiez le chemin du dossier contenant les images
# Spécifiez les coordonnées de la région d'intérêt (roi)
x, y, w, h = 10, 20, 100, 200  # Ajustez ces valeurs en fonction de votre besoin
def rognage(dossier, x, y, w, h):
    img_files = glob.glob(dossier, "*/png")
    os.makedirs(dossier)
    for img_file in img_files:
        # Lire l'image
        img = cv2.imread(img_file)
    
        # Vérifier si l'image a été correctement chargée
        if img is None:
            print(f"Impossible de charger l'image : {img_file}")
            continue
    
        # Rogner l'image
        roi = img[y:y+h, x:x+w]
    
        # Enregistrer l'image rognée
        cv.imwrite('image')
            
        