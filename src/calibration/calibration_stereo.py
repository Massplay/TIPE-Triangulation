import numpy as np
import cv2 as cv
import glob
import pickle
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D


#------------------------------------------------------------------------------------------------------
############################################ FONCTIONS ###############################################
#------------------------------------------------------------------------------------------------------

def acquerir_pts(chessboardSize, taille_carré_echequier, chemin_images1, chemin_images2):
    '''
    on lui rentre des photos de damier sous différents angles,
    l'algo obtient les différents points utiles pour la calibration

    Parameters
    ----------
    chessboardSize : tuple
        --> représente le nb de carré en largeur/longueur
    taille_carré_echequier : entier
        --> longueur en mm d'une arrete des carrés de l'échéquier
    chemin_images1 : string
        --> chemin du dossiers avec images échéquier prise par Cam1
    chemin_images2 : string
        --> chemin du dossiers avec images échéquier prise par Cam2

    Returns
    -------
    imgpoints1 : liste
        --> représente les points d'image des coins du damier pour Cam1
    imgpoints5 : liste
        --> représente les points d'image des coins du damier pour Cam5
    objpoints : liste
        --> coord 3D des coins du damier. Se base sur la taille réelle des carré du damier
    img1 : matrice d'image
        --> image capturée de Cam1 sous forme de matrice d'image
    img5 : matrice d'image
        --> image capturée de Cam5 sous forme de matrice d'image
    gray1 : matrice d'image
        --> représente img1 en nuance de gris
    gray5 : matrice d'image
        --> représente img5 en nuance de gris

    '''
    # termination criteria
    criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)
    # prepare object points, like (0,0,0), (1,0,0), (2,0,0) ....,(6,5,0)
    objp = np.zeros((chessboardSize[0] * chessboardSize[1], 3), np.float32)
    objp[:,:2] = np.mgrid[0:chessboardSize[0],0:chessboardSize[1]].T.reshape(-1,2)
    objp = objp * taille_carré_echequier
    # Arrays to store object points and image points from all the images.
    objpoints = [] # 3d point in real world space
    imgpoints1 = [] # 2d points in image plane.
    imgpoints5 = [] # 2d points in image plane.
    # chercher les images
    images1 = glob.glob(chemin_images1)   ## copie tout les chemins des fichiers qui suivent le modele entre ()
    images5 = glob.glob(chemin_images2)
    for images1, images5 in zip(images1,images5):
        img1 = cv.imread(images1)
        #img1 = cv.resize(img1, (int(img1.shape[1]/2), int(img1.shape[0]/2)))
        gray1 = cv.cvtColor(img1, cv.COLOR_BGR2GRAY)
        img5 = cv.imread(images5)
        #img5 = cv.resize(img5, (int(img5.shape[1]/2), int(img5.shape[0]/2)))
        gray5 = cv.cvtColor(img5, cv.COLOR_BGR2GRAY)
        # Find the chess board corners
        ret1, corners1 = cv.findChessboardCornersSB(gray1, chessboardSize, None)
        ret5, corners5 = cv.findChessboardCornersSB(gray5, chessboardSize, None)
        # If found, add object points, image points (after refining them)
        if ret1 and ret5 == True:
            objpoints.append(objp)
            corners1 = cv.cornerSubPix(gray1, corners1, (11,11), (-1,-1), criteria)
            imgpoints1.append(corners1)
            
            corners5 = cv.cornerSubPix(gray5, corners5, (11,11), (-1,-1), criteria)
            imgpoints5.append(corners5)
            
            # Draw and display the corners
            cv.drawChessboardCorners(img1, chessboardSize, corners1, ret1)
            cv.imwrite('img1.png', img1)
            cv.drawChessboardCorners(img5, chessboardSize, corners5, ret5)
            cv.imwrite('img5.png', img5)
            cv.waitKey(3000)


    cv.destroyAllWindows()
    return imgpoints1, imgpoints5, objpoints, img1, img5, gray1, gray5


def calibration(objpoints, imgpoints1, imgpoints5, frameSize, gray1, gray5,img1, img5):
    '''
    on lui rentre les points 2d des coins et 3D pour faire une calibration stéréo des caméras.
    on obtient plusieurs parametres notamment intrinsèques et surtout extrinsèques relatifs aux positions des 2 caméras

    Parameters
    ----------
    objpoints : liste
        --> coord 3D des coins du damier. Se base sur la taille réelle des carré du damier
    imgpoints1 : liste
        --> représente les points d'image des coins du damier pour Cam1
    imgpoints5 : liste
        --> représente les points d'image des coins du damier pour Cam5
    frameSize : tuple
        représente la résolution de l'image. Pour les cam de Mass et Mathis on a (4032, 3024)
    gray1 : matrice d'image
        --> représente img1 en nuance de gris
    gray5 : matrice d'image
        --> représente img5 en nuance de gris
    img1 : matrice d'image
        --> image capturée de Cam1 sous forme de matrice d'image
    img5 : matrice d'image
        --> image capturée de Cam5 sous forme de matrice d'image

    Returns
    -------
    projMatrix1 : matrice
        --> représente la matrice de projection de la CAm1 pour passer d'un repère 2D à 3D    
    projMatrix5 : matrice
        --> représente la matrice de projection de la CAm5 pour passer d'un repère 2D à 3D
    '''
    ret, cameraMatrix1, dist1, rvecs1, tvecs1 = cv.calibrateCamera(objpoints, imgpoints1, frameSize, None, None)
    height1, width1, channels1 = img1.shape
    newCameraMatrix1, roi1 = cv.getOptimalNewCameraMatrix(cameraMatrix1, dist1, (width1, height1), 1, (width1, height1))
    
    ret, cameraMatrix5, dist5, rvecs5, tvecs5 = cv.calibrateCamera(objpoints, imgpoints5, frameSize, None, None)
    height5, width5, channels5 = img5.shape
    newCameraMatrix5, roi5 = cv.getOptimalNewCameraMatrix(cameraMatrix5, dist5, (width5, height5), 1, (width5, height5))
    
    ######################### Stereo Vision Calibration ######################################
    flags = 0
    flags = cv.CALIB_FIX_INTRINSIC
    # Here we fix the intrinsic camara matrixes SO that only Rot, Trns, Emat and Fmat are calculated.
    # Hence intrinsic parameters are the same
    criteria_stereo= (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)
    # This step is performed to transformation between the two cameras and calculate Essential and Fundamenatl m.
    retStereo, newCameraMatrix1, dist1, newCameraMatrix5, dist5, rot, trans, essentialMatrix, fundamentalMatrix = cv.stereoCalibrate(objpoints,
                        imgpoints1, imgpoints5, newCameraMatrix1, dist1, newCameraMatrix5, dist5, gray1.shape[::-1], criteria_stereo, flags)
    
    ######################## Stereo Rectification ############################################
    rectifyScale = 1
    rect1, rect5, projMatrix1, projMatrix5, Q, roi1, roi5 = cv.stereoRectify(newCameraMatrix1, dist1, newCameraMatrix5, dist5, gray1.shape[::-1], rot, trans, rectifyScale, (0,0))
    stereoMap1 = cv.initUndistortRectifyMap(newCameraMatrix1, dist1, rect1, projMatrix1, gray1.shape[::-1], cv.CV_16SC2)
    stereoMap5 = cv.initUndistortRectifyMap(newCameraMatrix5, dist5, rect5, projMatrix5, gray5.shape[::-1], cv.CV_16SC2)
    
    cv_file = cv.FileStorage('stereoMap.xml', cv.FILE_STORAGE_WRITE)
    cv_file.write('stereoMapL_x',stereoMap1[0])
    cv_file.write('stereoMapL_y',stereoMap5[1])
    cv_file.write('stereoMapR_x',stereoMap1[0])
    cv_file.write('stereoMapR_y',stereoMap5[1])
    cv_file.release()
    
    ############## UNDISTORTION #####################################################
    img = cv.imread('C:/Users/maceo/Documents/Coffre/CPGE/TIPE/Calibration/DATA/CamL-1913001/Capture_rognee (13).png')
    h,  w = img.shape[:2]
    newCameraMatrix1, roi = cv.getOptimalNewCameraMatrix(cameraMatrix1, dist1, (w,h), 1, (w,h))
    # Undistort
    dst = cv.undistort(img, cameraMatrix1, dist1, None, newCameraMatrix1)
    # crop the image
    x, y, w, h = roi
    dst = dst[y:y+h, x:x+w]
    cv.imwrite('caliResult1.png', dst)
    # Undistort with Remapping
    mapx, mapy = cv.initUndistortRectifyMap(cameraMatrix1, dist1, None, newCameraMatrix1, (w,h), 5)
    dst = cv.remap(img, mapx, mapy, cv.INTER_LINEAR)
    # crop the image
    x, y, w, h = roi
    dst = dst[y:y+h, x:x+w]
    cv.imwrite('caliResult2.png', dst)  
    # Reprojection Error
    mean_error = 0
    for i in range(len(objpoints)):
        imgpoints, _ = cv.projectPoints(objpoints[i], rvecs1[i], tvecs1[i], cameraMatrix1, dist1)
        error = cv.norm(imgpoints1[i], imgpoints, cv.NORM_L2)/len(imgpoints1)
        mean_error += error
    total_error = mean_error/len(objpoints)
    print('coeff de distorsion de la caméra 1 est de ', dist1)
    print('\ncoeff de distorsion de la camera 5 est de ', dist5)
    print('\nNew_Matrice de Camera1 :', newCameraMatrix1)
    print('\nNew_Matrice de Camera5 :', newCameraMatrix5)
    print('\nMatrice de Camera1 :', cameraMatrix1)
    print('\nMatrice de Camera5 :', cameraMatrix5)
    print('\nmatrice de projection 1 :', projMatrix1)
    print('\nmatrice de projection 5 :', projMatrix5)
    print('\nmatrice de rotation: ', rot)
    print('\nmatrice de translation : ', trans)
    print('\nmatrice essentielle :', essentialMatrix)
    print('\nerreur totale : ', total_error)
    
    return projMatrix1, projMatrix5, rot, trans, newCameraMatrix1, newCameraMatrix5, dist1, dist5


def verifier_taille_listes(liste1, liste2, liste3, liste4):
    # Vérifier si les listes ont la même taille
    tailles = [len(liste1), len(liste2), len(liste3), len(liste4)]
    taille_min = min(tailles)
    taille_max = max(tailles)

    if taille_min != taille_max:
        # Supprimer les éléments en trop dans les listes plus grandes
        liste1 = liste1[:taille_min]
        liste2 = liste2[:taille_min]
        liste3 = liste3[:taille_min]
        liste4 = liste4[:taille_min]

    return liste1, liste2, liste3, liste4

def listes_to_coord(liste_x_mass, liste_y_mass, liste_x_math, liste_y_math):
    coord_mass = []
    coord_math = []
    for i in range(len(liste_x_mass)):
        coord_mass.append([0]*2)
        coord_mass[i][0] = liste_x_mass[i]
        coord_mass[i][1] = liste_y_mass[i]
        coord_math.append([0]*2)
        coord_math[i][0] = liste_x_math[i]
        coord_math[i][1] = liste_y_math[i]
    return coord_mass, coord_math
        
    
#------------------------------------------------------------------------------------------------------
########################### Programme Principale ######################################################
#------------------------------------------------------------------------------------------------------

imgpoints1, imgpoints5, objpoints, img1, img5, gray1, gray5 = acquerir_pts((8,13), 7, 
                                                             'C:/Users/maceo/Documents/Coffre/CPGE/TIPE/Calibration/DATA/CAMMass/*.jpg', 
                                                             'C:/Users/maceo/Documents/Coffre/CPGE/TIPE/Calibration/DATA/CAMMath/*.jpg')
projMatrice1, projMatrice5, rot , trans, newCameraMatrix1, newCameraMatrix5, dist1, dist5 = calibration(objpoints, imgpoints1, imgpoints5, (4032,2268), gray1, gray5, img1, img5)   


################################
## Passage de pts 2D en pt 3D ##
###############################

# verifier que les listes sont de la bonne taille !
liste_x_mass, liste_y_mass, liste_x_math, liste_y_math = verifier_taille_listes([427, 434, 434, 435, 436, 436, 433, 433, 434, 433, 430, 430, 433, 437, 442, 447, 453, 457, 463, 470, 476, 485, 496, 507, 517, 529, 540, 551, 564, 575, 584, 594, 609, 623, 635, 647, 660, 673, 686, 700, 712, 723, 734, 747, 760, 772, 786, 798, 810, 821, 832, 843, 853, 864, 873, 883, 901, 910, 919, 927, 936, 945, 954, 963, 973, 981, 991, 1002, 1015, 1026, 1037, 1049, 1062, 1075, 1087, 1101, 1115, 1128, 1142, 1156, 1171, 1186, 1199, 1210, 1221, 1234, 1247, 1260, 1273, 1288, 1299, 1313, 1326, 1340, 1352, 1364, 1376, 1388, 1400, 1410, 1420, 1429, 1436, 1445, 1454, 1462, 1470, 1480, 1490, 1501, 1512, 1522, 1531, 1539, 1545, 1550, 1552, 1552, 1552, 1553, 1554, 1554, 1553],
                                                                                [883, 882, 883, 883, 883, 881, 876, 869, 864, 854, 839, 825, 813, 801, 789, 777, 765, 752, 742, 731, 722, 714, 708, 701, 693, 686, 680, 675, 672, 668, 663, 660, 659, 657, 653, 648, 644, 640, 635, 630, 624, 617, 611, 607, 602, 596, 591, 586, 581, 578, 574, 571, 566, 562, 559, 556, 555, 557, 561, 565, 571, 577, 582, 586, 590, 594, 598, 605, 611, 617, 623, 630, 638, 646, 653, 659, 665, 670, 675, 681, 687, 694, 701, 707, 711, 717, 723, 728, 732, 739, 743, 749, 755, 762, 768, 775, 783, 792, 801, 809, 818, 827, 835, 845, 854, 863, 872, 881, 891, 901, 912, 921, 930, 938, 944, 949, 952, 953, 955, 959, 965, 969, 974],
                                                                                [1298, 1297, 1297, 1297, 1297, 1297, 1297, 1297, 1298, 1298, 1299, 1299, 1299, 1299, 1300, 1301, 1303, 1302, 1304, 1304, 1304, 1303, 1302, 1302, 1298, 1297, 1295, 1297, 1297, 1293, 1288, 1288, 1287, 1286, 1283, 1281, 1278, 1274, 1270, 1265, 1261, 1258, 1256, 1254, 1252, 1246, 1242, 1239, 1237, 1236, 1234, 1232, 1228, 1227, 1223, 1219, 1216, 1212, 1206, 1200, 1191, 1185, 1175, 1166, 1156, 1145, 1136, 1127, 1119, 1113, 1105, 1099, 1092, 1087, 1082, 1076, 1070, 1064, 1059, 1052, 1048, 1045, 1040, 1035, 1030, 1022, 1018, 1011, 989, 972, 957, 951, 941, 933, 923, 905, 898, 885, 871, 853, 836, 820, 807, 791, 776, 767, 751, 736, 720, 700, 681, 660, 640, 621, 605, 587, 575, 563, 553, 552, 552, 550, 550, 546, 546, 546, 546, 546, 546, 546], 
                                                                                [631, 632, 635, 636, 637, 637, 637, 637, 637, 636, 630, 624, 619, 608, 595, 583, 573, 563, 553, 544, 534, 524, 515, 507, 500, 493, 489, 482, 476, 473, 472, 468, 465, 461, 456, 453, 453, 450, 444, 438, 434, 429, 424, 419, 412, 402, 393, 384, 373, 364, 357, 348, 343, 334, 328, 321, 314, 308, 305, 299, 296, 297, 297, 301, 305, 310, 315, 320, 326, 329, 332, 335, 341, 346, 353, 356, 361, 372, 383, 393, 403, 406, 409, 414, 421, 428, 437, 441, 431, 422, 416, 417, 423, 427, 434, 461, 481, 497, 507, 515, 523, 531, 538, 546, 554, 564, 571, 580, 591, 603, 611, 618, 625, 631, 635, 641, 644, 646, 646, 646, 646, 646, 646, 646, 646, 646, 644, 644, 644, 644])

# passer des listes de x et y aux coordonnées !
coord_mass, coord_math = listes_to_coord(liste_x_mass, liste_y_mass, liste_x_math, liste_y_math)
coord_mass = np.array(coord_mass)
coord_math = np.array(coord_math)
coord_mathf=coord_math*1.0
coord_massf=coord_mass*1.0

## Normalisé les coordonnées

#coord_massf = cv.undistort(coord_massf, newCameraMatrix1, dist1)
#coord_mathf = cv.undistort(coord_mathf, newCameraMatrix5, dist5)

#####################
### Triangulation ###
#####################
pts_espace4 = cv.triangulatePoints(projMatrice1, projMatrice5, coord_massf.T, coord_mathf.T)
pts_espace =pts_espace4
print(pts_espace)
'''
pts_espace = pts_espace/pts_espace[3]
#pts_espace = cv.convertPointsFromHomogeneous(pts_espace4.T)
#pts_espace = pts_espace.tolist()




## passer dans le repère monde ##
liste_coord_espace = pts_espace
new_liste = [0]*len(liste_coord_espace)
for i in range(len(pts_espace)):
    liste_coord_espace[i] = pts_espace[i][0]

print('coord = ',liste_coord_espace)

liste_coordW = [0]*len(liste_coord_espace)
for i in range(len(liste_coord_espace)):
    liste_coordW[i] = np.dot(rot, np.array(liste_coord_espace[i])+ trans).tolist()[0]
    #liste_coordW = liste_coordW.tolist()
  

x = []
y = []
z = []
for i in range(len(pts_espace)):
    x.append(pts_espace[i][0])#[0])
    y.append(pts_espace[i][1])#[1])
    z.append(pts_espace[i][2])#[2])
    
print('x = ')
print(x)
print('y= ')
print(y)
print('z = ')
print(z)
'''  



# Supposons que 'pts_espace' est votre array numpy de points 3D
# pts_espace = np.array([[X1, X2, ..., XN], [Y1, Y2, ..., YN], [Z1, Z2, ..., ZN]])

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

pts_espace = np.squeeze(pts_espace)
print(pts_espace)

# Tracer le nuage de points
ax.scatter(pts_espace[2],pts_espace[0] , - pts_espace[1])
print('x = ', pts_espace[0])
print('y = ', pts_espace[1])
print('z = ', pts_espace[2])
# Nommer les axes
ax.set_xlabel('X Label')
ax.set_ylabel('Y Label')
ax.set_zlabel('Z Label')

# Afficher le graphique
plt.show()






















