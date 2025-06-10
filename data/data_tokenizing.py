import pandas as pd 
import numpy as np 
import os 
import sys 
import csv 


def load_data():
    #nrows #usecols 
    data_set = pd.read_csv('scam_posts.csv', usecols = ["body"], nrows = 500 )
    filtered = data_set[data_set["body"].apply(lambda x: ("[deleted]" not in str(x).lower()) and ("[removed]" not in str(x).lower()))]
    create_file(filtered)

def create_file(data_set): 
    with open('spam.csv', 'w', newline='', encoding= 'utf-8') as file: 
        writer = csv.writer(file)
        writer.writerow(["body"])
        for row in data_set["body"]: 
            writer.writerow([row])

load_data()


