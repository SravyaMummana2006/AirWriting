# utils.py
import cv2
import numpy as np

def create_canvas(frame):
    return np.zeros_like(frame)

def merge_canvas(frame, canvas, alpha=0.5):
    return cv2.addWeighted(frame, alpha, canvas, 1-alpha, 0)
