import pandas as pd 
import numpy as np 
import os 
import sys 
import csv 


def load_data():
    #nrows #usecols 
    data_set = pd.read_csv('scam_posts.csv', usecols = ["title"], nrows = 500 )
    #filtered = data_set[data_set["title"].apply(lambda x: "[deleted]" not in str(x).lower())]
    create_file(data_set)

def create_file(data_set): 
    with open('spam.csv', 'w', newline='', encoding= 'utf-8') as file: 
        writer = csv.writer(file)
        writer.writerow(["title"])
        for row in data_set["title"]: 
            writer.writerow([row])

load_data()


