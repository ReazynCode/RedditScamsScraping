import pandas as pd 
import numpy as np 
import os 
import sys 
import csv 
import pytesseract 
import cv2 
from PIL import Image 
import requests 
from io import BytesIO #Reads memory from file
import re 
import praw 



def fix_encoding(text):
    try:
        return text.encode('latin1').decode('utf-8')
    except:
        return text

def normalize(text):
    text = str(text).lower()
    text = text.replace("\n", " ").replace("\r", " ")
    text = ' '.join(text.split())
    return text

def clean_reddit_format(text):
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", text)
    text = re.sub(r"^\>+", '', text, flags=re.MULTILINE)
    text = re.sub(r"http\S+", "", text)  # remove links
    return text



def clean_text(text):
    text = fix_encoding(text)
    text = normalize(text)
    text = clean_reddit_format(text)
    return text

def preprocess_and_ocr(pil_img):

    #  Convert to grayscale
    pil_img = pil_img.convert("L")  # L mode = grayscale
    img = np.array(pil_img)

    #  Simple light sharpening (skip bilateral filter)
    kernel = np.array([[0, -1, 0],
                       [-1, 5,-1],
                       [0, -1, 0]])
    img = cv2.filter2D(img, -1, kernel)

    #  Resize (light upscaling)
    img = cv2.resize(img, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)

    # Binary threshold (no inversion needed here)
    _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # back to PIL and OCR
    processed_img = Image.fromarray(img)
    text = pytesseract.image_to_string(processed_img, config="--psm 6")  # Assume block of text
    return text.strip()


def load_data():
    data_set = pd.read_csv('scam_posts.csv', usecols=["body", "url", "title"], chunksize=600)
    clean_rows = []
    clean_images = []
    limit = 1000
    total = 0 

    for chunk in data_set:
        # Apply filter
        filtered = chunk[chunk["body"].apply(lambda x: "[deleted]" not in str(x).lower() and "[removed]" not in str(x).lower())]  
        if(total + len(filtered) >= limit): #Calculation to get the set amount of filters 
            filtered = filtered.head(limit - total)  #How much u have left before filtered hits the limit 
        
        for index, row in filtered.iterrows(): 
            body = clean_text(row["body"])
            url = row["url"].strip()
            title = row["title"]

            image_text = ""
            if(url.lower().endswith("jpg") or url.lower().endswith("png") or "imgur" in url.lower()): 
                try:
                    r = requests.get(url, auth=('user', 'pass'))
                    if(r.status_code != 200): 
                        r = requests.get(url, auth=('user', 'pass'))
                        if(r.status_code != 200):
                            pass 
                    else:
                        image_data = r.content #read the bytes of the data
                        image_file = BytesIO(image_data) #Put it as an object in BytesIO
                        image = Image.open(image_file)
                        image_text = preprocess_and_ocr(image)      #Use open CV to fully preprocess if accuracy isn't right 
                        image_text = clean_text(image_text)
                        if(image_text == ""):
                            pass 
                        else: 
                            image_text = image_text.strip()

                except requests.exceptions.RequestException:
                    pass
            if body or image_text: 
                 #if body == "nan" and image_text.strip() == "": 
                    #continue 
                clean_rows.append({"body":body, "image": image_text, "title": title})
                        
        total += len(filtered)
        if(total >= limit):
            break

    final_df = pd.DataFrame(clean_rows)
    final_df.reset_index(drop = True, inplace = True)
    create_file(final_df)



def create_file(data_set): 
    with open('spam.csv', 'w', newline='', encoding= 'utf-8') as file: 
        writer = csv.writer(file)
        writer.writerow(["body", "image","title"])
        for index, row in data_set.iterrows(): 
            writer.writerow([row["body"], row["image"], row["title"]])

load_data()


