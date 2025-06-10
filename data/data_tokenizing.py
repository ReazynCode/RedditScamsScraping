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


def load_data():
    data_set = pd.read_csv('scam_posts.csv', usecols=["body", "url"]chunksize=600)
    clean_rows = []
    clean_images = []
    limit = 1000
    total = 0 

    for chunk in data_set:
        # Apply filter
        filtered = chunk[chunk["body"].apply(
            lambda x: "[deleted]" not in str(x).lower() and "[removed]" not in str(x).lower()
        )]
        filteredimage = chunk[chunk["url"].apply(lambda x: str(x).lower().endswith("jpg"))]
        for index, row in filteredimage.iterrows(): 
            url = row["url"]
            if(url.lower().endswith("jpg")): 
                try:
                    r = requests.get(url, auth=('user', 'pass'))
                    if(r.status_code != 200): 
                        r = requests.get(url, auth=('user, pass'))
                        if(r.status_code != 200):
                            pass 
                    else:
                        image_data = r.content #read the bytes of the data
                        image_file = BytesIO(image_data) #Put it as an object in BytesIO
                        image = Image.open(image_file)
                        image = image.convert('L')
                        image_text = pytesseract.image_to_string(image) #Use open CV to fully preprocess if accuracy isn't right 
                        if(image_text == ""):
                            pass 
                        else: 
                            image_text.strip()
                            image_text.split()
                            clean_images.append(image_text)


                except requests.exceptions.RequestException:
                    pass

        #Removing Na from the dataset
        filtered = filtered[filtered["body"].notna() & ["url"].notna()]

        if(total + len(filtered) >= limit): 
            filtered = filtered.head(limit - total)
        clean_rows.append(filtered)
        total += len(filtered)
        if(total >= limit):
            break

    final_df = pd.concat(clean_rows, ignore_index=True)
    create_file(final_df)


def create_file(data_set): 
    with open('spam.csv', 'w', newline='', encoding= 'utf-8') as file: 
        writer = csv.writer(file)
        writer.writerow(["body"])
        for row in data_set["body"]: 
            writer.writerow([row])

load_data()


