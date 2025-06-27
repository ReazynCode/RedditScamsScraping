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
import time 
import random
import configparser 
from datetime import datetime 

API_KEY  = "https://api.imgur.com/3/gallery/"
IMGUR_API =  {"Authorization":"Client-ID a45ba3dbcd90964" } #Secret need to fix this 

#6/18 implement checks for multiple gallerys and also implement random and test ocr for imgur. 
#Imgur API and implementation; implement this using a case here I can add the jpg at the end of the link and then the other thing at the beginning?  
#Random coverage 
#impementing reading links that can be in the body.If links in body exist just put them in the image category. Make the json 
#More flexiable image 
#90 percent accurate
#url detect to get links
# Find urls in the OCR to see what they are being linked to  
#possibly implement the url-extract library 


'''
input: string text 
output: fixed string text 
This function fixes the incoding by encoding utf-8 characters that 
were potentially interpreted as LAtin-1 


'''
def fix_encoding(text):
    try:
        return text.encode('latin1').decode('utf-8')
    except:
        return text

'''
Input: string text
output: string text 

This function makes all of the text into one line for easier csv file reading 
'''
def normalize(text):
    text = str(text).lower()
    text = text.replace("\n", " ").replace("\r", " ")
    text = ' '.join(text.split())
    return text


'''
Input: Text 
Output: text 

This function provides clean reddit formatting. 
'''
def clean_reddit_format(text):
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text) #Removes bold text 
    text = re.sub(r"\*(.*?)\*", r"\1", text) #Removes italic formatting 
    text = re.sub(r"^\>+", '', text, flags=re.MULTILINE) #Reddit quote formatting 
    return text


''''
Input: string Text 
Output: string Text 

This function cleans the text by adding encoding for emojis and other special characters.
It uses the normalize function to make the text into one row instead of having new line spaces which will make the file 
hard to read. 
Uses the clean reddit format function to remove all of the special characters from reddit so its easy to read. 
Is a calling function. 
'''
def clean_text(text):
    text = fix_encoding(text)
    text = normalize(text)
    text = clean_reddit_format(text)
    return text


"""
Input: Image 
Output: Text included from the image from the OCR 

This function uses preprocessing and OCR to extract the text from the images

This is the source for the kernel sharpening matrix: 
https://docs.aspose.com/imaging/python-net/developer-guide/manipulating-images/kernel-filters/sharpen-filter/
"""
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

    # Binary threshold 
    _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # back to PIL and OCR
    processed_img = Image.fromarray(img)
    text = pytesseract.image_to_string(processed_img, config="--psm 6")  # Assume block of text
    return text.strip()


'''
Input: None 
output: Loaded dataframe

This function uses web scrapping and text cleaning/filtering to create a dataset of reddit scam messages 

'''
def load_data():
    config = configparser.ConfigParser()
    config.sections()
    config.read('praw.ini') #Remove ones that have the parenthesis
    reddit = praw.Reddit(
    client_id=config["OAuth"]["client_id"],
    client_secret=config["OAuth"]["client_secret"],
    user_agent=config["OAuth"]["user_agent"],username = config["OAuth"]["username"], password = config["OAuth"]["password"])
    random.seed()
    
    data_set = list(pd.read_csv('scam_posts.csv', usecols=["body", "url", "title"], chunksize=600))
    random.shuffle(data_set)
    
    limit = 100
    total = 0
    clean_rows = []

    for chunk in data_set:  # Processing chunks in random order
        # Apply filter
        filtered = chunk[chunk["body"].apply(lambda x: "[deleted]" not in str(x).lower() and "[removed]" not in str(x).lower())]  
        if(total + len(filtered) >= limit):
            filtered = filtered.head(limit - total)
        
        for index, row in filtered.iterrows(): 
            body = clean_text(row["body"])
            url = row["url"].strip()
            title = row["title"]
            body_urls = []
            image_text = ""
            if(any(keyword in body.lower() for keyword in["jpg", "png", "https", ".com", "www"])): 
                body_urls = body_url(body)


            time.sleep(0.5)
            
            if("reddit" in url.lower() and "gallery" in url.lower()):
                image_text = reddit_gallery(reddit,url)
            elif ("imgur" in url.lower() and "gallery" in url.lower()):
                image_text = imgur_gallery(url)     
            elif(url.lower().endswith("jpg") or url.lower().endswith("png") or "imgur" in url.lower()):
                    image_text = non_gallery(url) 
            if body or image_text: 
                if not (body== "nan" and image_text.strip() == ""):  
                    clean_rows.append({"body":body, "image": image_text, "title": title, "body_url":body_urls})
                            
        total += len(filtered)
        if(total >= limit):
            break

    final_df = pd.DataFrame(clean_rows)
    final_df.reset_index(drop = True, inplace = True)
    create_file(final_df)



def body_url(body) :
    extracted_urls = []    
    words = body.split()
    if("png" in body.lower() or "jpg" in body.lower()): #If the body url is an image 
            for word in words: 
                if word.startswith("https://"):
                    url = word.rstrip("?,.,!,?,;")

                    if("imgur" in url.lower() and "gallery" in url.lower()): 
                        image_text = imgur_gallery(url)
                        if(image_text): 
                            extracted_urls.append(image_text)
                    elif("reddit" in url.lower() and "gallery" in url.lower()): 
                        image_text = reddit_gallery(url)
                        if(image_text): 
                            extracted_urls.append(image_text)
                    else: 
                        image_text = non_gallery(url)
                        if image_text: 
                            extracted_urls.append(image_text)
    else:
        for word in words: 
            if any(keyword in word.lower() for keyword in ["https", "www", ".com", ]):
                extracted_urls.append(word)
    return extracted_urls






def non_gallery(url):
        url = url.strip("()")
        try:
            r = requests.get(url, auth=('user', 'pass'))
            if(r.status_code != 200): 
                r = requests.get(url, auth=('user', 'pass'))
                if(r.status_code != 200):
                    return ""
            else:
                image_data = r.content
                image_file = BytesIO(image_data)
                image = Image.open(image_file)
                image_text = preprocess_and_ocr(image)
                image_text = clean_text(image_text)
                if(image_text.strip()):
                    return image_text.strip() 
                else: 
                   return ""

        except requests.exceptions.RequestException:
            return ""
            


def reddit_gallery(reddit, url ):
    time.sleep(5)
    try: 
        gallery_urls = {}
        url = url.strip("()")
        image_link = reddit.submission(url= url)
        new_link = ""
        if hasattr(image_link, "media_metadata") and image_link.media_metadata: 
                for idx, image in enumerate(image_link.media_metadata.values()):
                    if image["s"] and image["s"].get("u"):
                        new_link = image["s"]["u"]
                        gallery_urls[idx] = new_link
                    else: 
                        print("There is no link")
                        continue
        if not gallery_urls:
            return ""

        for image in gallery_urls.values(): 
            if(("jpg") in image.lower() or ("png") in image.lower() or "imgur" in image.lower()):
                try:
                    r = requests.get(image, auth=('user', 'pass'))
                    if(r.status_code != 200): 
                        r = requests.get(image, auth=('user', 'pass'))
                        if(r.status_code != 200):
                            continue
                        else:
                            image_data = r.content
                            image_file = BytesIO(image_data)
                            image = Image.open(image_file)
                            image_text = preprocess_and_ocr(image)
                            image_text = clean_text(image_text)
                            if(image_text.strip()):
                                return image_text.strip()
                except requests.prawcore.exceptions.Forbidden:
                    print("Rate Exceeded.")
                    time.sleep(60)
                    try: 
                        image_link = reddit.submission(url = url)
                    except: 
                        print("Still rate limit")
                        continue

                except requests.exceptions.RequestException:
                    continue
        return ""
    except requests.exceptions.RequestException:
        print("Gallery error") 
        return ""

def imgur_gallery(url):
    url = url.strip("()")
    imgur_images = {}
    gallery_id = url.strip("/").split("/")[-1]
    api_url =  f"{API_KEY}{gallery_id}" #Put this as a constant 
    try:
        r = requests.get(api_url, headers= IMGUR_API)
        if(r.status_code == 404):
            print("Page doesnt exist")
        elif(r.status_code != 200):
            r = requests.get(url, headers = IMGUR_API)
            if(r.status_code != 200):
                print("baaa")
                return "" 
        else: 
            data = r.json()
            if data["data"] and "images" in data["data"]: 
                for idx, value in enumerate (data["data"]["images"]):
                    if("link" in value and data["data"]["images_count"] >= 1): 
                        if(data["data"]["images_count"] > 10): 
                            continue
                        else:                                       
                            imgur_images[idx] = value["link"]
                            print("worked")
                            print(imgur_images)
            if not imgur_images:
                print("failed")
                return "" 
            else: 
                for image in imgur_images.values(): 
                    if "imgur.com" in image and not (image.endswith('.jpg') or image.endswith('.png')):
                        image = image + ".jpg"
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
                                image_data = r.content
                                image_file = BytesIO(image_data)
                                image = Image.open(image_file)
                                image_text = preprocess_and_ocr(image)
                                image_text = clean_text(image_text)
                                if(image_text.strip()):
                                    return image_text.strip()
                                else: 
                                    return ""
                        except requests.exceptions.RequestException:
                            continue
                return ""
    except requests.exceptions.RequestException:
        return ""





'''
Input: Data_set in a dataframe 
Output: CSV file 

This function creates a CSV file from the dataframe we have 
'''
def create_file(data_set): 
    with open('spam.csv', 'w', newline='', encoding= 'utf-8') as file: 
        writer = csv.writer(file)
        writer.writerow(["body", "image","title", "body_url"])
        for index, row in data_set.iterrows():
            body_url_str = "; ".join(row["body_url"] if row["body_url"] else [])
            writer.writerow([row["body"], row["image"], row["title"], body_url_str])

def body_url(body) :
    extracted_urls = []    
    words = body.split()
    if("png" in body.lower() or "jpg" in body.lower()): #If the body url is an image 
            for word in words: 
                if word.startswith("https://"):
                    url = word.rstrip("?,.,!,?,;")

                    if("imgur" in url.lower() and "gallery" in url.lower()): 
                        image_text = imgur_gallery(url)
                        if(image_text): 
                            extracted_urls.append(image_text)
                    elif("reddit" in url.lower() and "gallery" in url.lower()): 
                        image_text = reddit_gallery(url)
                        if(image_text): 
                            extracted_urls.append(image_text)
                    else: 
                        image_text = non_gallery(url)
                        if image_text: 
                            extracted_urls.append(image_text)
    else:
        for word in words: 
            if any(keyword in word.lower() for keyword in ["https", "www", ".com", ]):
                extracted_urls.append(word)
    return extracted_urls


'''
This file is made to create a dataset with the ocr to implement into the all posts coding 
'''


def ocr_filtered(filtered): #Make another argument of the reddit post so I can pass that 
    url = filtered
    image_text = ""
    config = configparser.ConfigParser()
    config.sections()
    config.read('praw.ini') #Remove ones that have the parenthesis
    reddit = praw.Reddit(
    client_id=config["OAuth"]["client_id"],
    client_secret=config["OAuth"]["client_secret"],
    user_agent=config["OAuth"]["user_agent"],username = config["OAuth"]["username"], password = config["OAuth"]["password"]) 
    if("reddit" in url.lower() and "gallery" in url.lower()):
        image_text = reddit_gallery(reddit,url)
    elif ("imgur" in url.lower() and "gallery" in url.lower()):
        image_text = imgur_gallery(url)     
    elif(url.lower().endswith("jpg") or url.lower().endswith("png") or "imgur" in url.lower()):
        image_text = non_gallery(url) 

    return image_text 






load_data()


