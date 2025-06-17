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
import json 


#Imgur API and implementation; implement this using a case here I can add the jpg at the end of the link and then the other thing at the beginning?  
#Random coverage 
#impementing reading links that can be in the body.If links in body exist just put them in the image category. Make the json 
#More flexiable image 
#90 percent accurate 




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
#url detect to get links 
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
    pil_img = pil_img.convert("L")  #  grayscale
    img = np.array(pil_img)

    #  Simple light sharpening 
    kernel = np.array([[0, -1, 0],
                       [-1, 5,-1],
                       [0, -1, 0]])
    img = cv2.filter2D(img, -1, kernel)

    #Resizing
    img = cv2.resize(img, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)

    # Binary threshold (no inversion needed here)
    _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # back to PIL and OCR
    processed_img = Image.fromarray(img)
    text = pytesseract.image_to_string(processed_img, config="--psm 6")  # Assume block of text
    return text.strip()


def load_data():
    data_set = pd.read_csv('scam_posts.csv', usecols=["body", "url", "title"], chunksize=600)
    limit = 200
    total = 0 
    clean_rows = []

    for chunk in data_set:
        # Apply filter
        filtered = chunk[chunk["body"].apply(lambda x: "[deleted]" not in str(x).lower() and "[removed]" not in str(x).lower())]  
        if(total + len(filtered) >= limit): #Calculation to get the set amount of filters 
            filtered = filtered.head(limit - total)  #How much u have left before filtered hits the limit 
        
        for index, row in filtered.iterrows(): 
            body = clean_text(row["body"])
            url = row["url"].strip()
            title = row["title"]
            gallery_urls = {}
            image_text = ""
            if("reddit" in url.lower() and "gallery" in url.lower()):
                reddit = praw.Reddit(client_id = "", client_secret = "", username =  "", user_agent="", password = "") #use your own 
                image_link = reddit.submission(url= url) #Making the praw API call to retreive information about the link 
                new_link = ""
                if hasattr(image_link, "media_metadata") and image_link.media_metadata: 
                    for index, image in enumerate(image_link.media_metadata.values()):
                        if image["s"] and image["s"].get("u"): #source dictionary 
                            new_link = image["s"]["u"] #dictionary of the url link of the image that I can use for OCR
                            gallery_urls[index] = new_link
                        else: 
                            print("There is no link")
                            continue
                if not gallery_urls:   #no url exists have this check to save time complexity 
                    continue 

                for image in gallery_urls.values(): 
                    if(("jpg") in image.lower() or ("png") in image.lower() or "imgur" in image.lower()):
                        try:
                            r = requests.get(image, auth=('user', 'pass'))
                            if(r.status_code != 200): 
                                r = requests.get(image, auth=('user', 'pass'))
                                if(r.status_code != 200):
                                    continue
                            else:
                                image_data = r.content #read the bytes of the data
                                image_file = BytesIO(image_data) #Put it as an object in BytesIO
                                image = Image.open(image_file)
                                image_text = preprocess_and_ocr(image)      #Use open CV to fully preprocess if accuracy isn't right 
                                image_text = clean_text(image_text)
                                if(image_text.strip() == ""):
                                    continue 
                                else: 
                                    image_text = image_text.strip()

                        except requests.exceptions.RequestException:
                            continue
                        if body or image_text: 
                            if body == "nan" and image_text.strip() == "": 
                                continue 
                            clean_rows.append({"body":body, "image": image_text, "title": title})
            
            elif ("imgur" in url.lower() and "gallery" in url.lower()):
                imgur_images = {}
                headers = {"Authorization":"Client-ID a45ba3dbcd90964" }
                gallery_id = url.strip("/").split("/")[-1] #syntax for imgur api 
                api_url =  f"https://api.imgur.com/3/gallery/{gallery_id}" #syntax 
                try:
                    r = requests.get(api_url, headers= headers)
                    if(r.status_code == 404):
                        print("Page doesnt exist")
                    elif(r.status_code != 200):
                        r = requests.get(url, headers = headers)
                        if(r.status_code != 200):
                            print("baaa")
                            continue 
                    else: 
                        data = r.json() #when you do an api call it returns a json file back    
                        print(r.json())
                        if data["data"] and "images" in data["data"]: 
                            for value in data["data"]["images"]:
                                if("link" in value and data["data"]["images_count"] > 1):                                       
                                    for(key_index), vals in enumerate(value["link"]):
                                        imgur_images[key_index] = vals
                                        print("worked for multiple links")
                                        print(imgur_images)
                                else: 
                                    if("link" in value): 
                                        imgur_images[0] = value["link"]
                                        print("Worked for singular link")
                                        print(imgur_images)
                        if not imgur_images:
                            print("failed")
                            continue 
                        else: 
                            for image in imgur_images.values(): 
                                if(("jpg") in image.lower() or ("png") in image.lower() or "imgur" in image.lower()):
                                    try:
                                        r = requests.get(image, auth=('user', 'pass'))
                                        if(r.status_code == 404):
                                            print("Page doesnt exist")
                                            continue
                                        elif(r.status_code != 200): 
                                            r = requests.get(image, auth=('user', 'pass'))
                                            if(r.status_code != 200):
                                                continue
                                        else:
                                            image_data = r.content #read the bytes of the data
                                            image_file = BytesIO(image_data) #Put it as an object in BytesIO
                                            image = Image.open(image_file)
                                            image_text = preprocess_and_ocr(image)      #Use open CV to fully preprocess if accuracy isn't right 
                                            image_text = clean_text(image_text)
                                            if(image_text.strip() == ""):
                                                continue 
                                            else: 
                                                image_text = image_text.strip()

                                    except requests.exceptions.RequestException:
                                        continue
                                    if body or image_text: 
                                        if body == "nan" and image_text.strip() == "": 
                                            continue 
                                        clean_rows.append({"body":body, "image": image_text, "title": title})
            
                except requests.exceptions.RequestException:
                    continue


            else:      
                if(url.lower().endswith("jpg") or url.lower().endswith("png") or "imgur" in url.lower()): 
                    try:
                        r = requests.get(url, auth=('user', 'pass'))
                        if(r.status_code != 200): 
                            r = requests.get(url, auth=('user', 'pass'))
                            if(r.status_code != 200):
                                continue 
                        else:
                            image_data = r.content #read the bytes of the data
                            image_file = BytesIO(image_data) #Put it as an object in BytesIO
                            image = Image.open(image_file)
                            image_text = preprocess_and_ocr(image)      #Use open CV to fully preprocess if accuracy isn't right 
                            image_text = clean_text(image_text)
                            if(image_text.strip() == ""):
                                continue 
                            else: 
                                image_text = image_text.strip()

                    except requests.exceptions.RequestException:
                        continue
                if body or image_text: 
                    if body == "nan" and image_text.strip() == "": 
                        continue 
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


