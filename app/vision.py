"""OpenCV calibration prototype for a controlled, synthetic dial geometry.
Real gauge photos require calibration, perspective correction and validation.
"""
import math
import cv2
import numpy as np

SIZE=240; CENTER=(120,120); RADIUS=87

def synthetic_dial(value):
    image=np.full((SIZE,SIZE,3),248,np.uint8)
    cv2.circle(image,CENTER,100,(35,35,35),2)
    for v in range(0,101,10):
        angle=math.radians(135+v*2.7)
        p=lambda r:(round(120+r*math.cos(angle)),round(120+r*math.sin(angle)))
        cv2.line(image,p(91),p(100),(75,75,75),2)
    angle=math.radians(135+value*2.7)
    tip=(round(120+RADIUS*math.cos(angle)),round(120+RADIUS*math.sin(angle)))
    cv2.line(image,CENTER,tip,(0,0,220),4)
    cv2.circle(image,CENTER,5,(35,35,35),-1)
    return image

def read_dial(image):
    # Red needle segmentation followed by farthest-pixel direction estimation.
    blue,green,red=cv2.split(image)
    mask=(red>150)&(green<80)&(blue<80)
    ys,xs=np.where(mask)
    if len(xs)<10: raise ValueError('Needle not detected')
    distances=(xs-120)**2+(ys-120)**2
    far=distances>=np.percentile(distances,95)
    angle=math.degrees(math.atan2(float(ys[far].mean()-120),float(xs[far].mean()-120)))%360
    sweep=(angle-135)%360
    if sweep>355: sweep=0
    if sweep>275: raise ValueError('Needle is outside calibrated sweep')
    return round(min(100,sweep/2.7),1)
