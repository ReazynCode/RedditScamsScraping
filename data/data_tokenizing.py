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
    data_set = pd.read_csv('scam_posts.csv', usecols=["body", "url"], chunksize=600)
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
            body = row["body"]
            url = row["url"].strip()
            image_text = ""
            if(url.lower().endswith("jpg")): 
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
                        image = image.convert('L')
                        image_text = pytesseract.image_to_string(image) #Use open CV to fully preprocess if accuracy isn't right 
                        if(image_text == ""):
                            pass 
                        else: 
                            image_text = image_text.strip()

                except requests.exceptions.RequestException:
                    pass
            if body or image_text: 
                clean_rows.append({"body":body, "image": image_text})
                        
        total += len(filtered)
        if(total >= limit):
            break

    final_df = pd.DataFrame(clean_rows)
    final_df.reset_index(drop = True, inplace = True)
    create_file(final_df)


def create_file(data_set): 
    with open('spam.csv', 'w', newline='', encoding= 'utf-8') as file: 
        writer = csv.writer(file)
        writer.writerow(["body", "image"])
        for index, row in data_set.iterrows(): 
            writer.writerow([row["body"], row["image"]])

load_data()


