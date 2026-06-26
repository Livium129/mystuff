import re
import pandas as pd
import numpy as np
import csv
import json

def find_between(str, start, end=',"'):
    return re.search(f'{start}(.*?){end}', str).group(1)

def convert_combos(modstring): #this is some PYTHONIC coding
    return (0 if modstring == 'fl' else (1 if modstring == 'hdfl' else 2))

def titlecull(titles): #a bunch of stupid rules that i need to make the title parse work
    for title in titles:
        if title.endswith("[]"):
            title = title[:-3]
        if '"' in title:
            title = title.replace('"', r'\"')
   
    return titles

def combine_data_helper(check, base, check_cols, lim=3000):
    fails = pd.DataFrame()
    j = j_prev = 0
    for i in range(check.shape[0]):
        added = False
        while(not added):
            if check.at[i, check_cols[0]] == base.at[j, check_cols[1]]:
                base.at[j, "sr"] = check.at[i, "attributes"]["star_rating"]
                j_prev = j
                added = True

            elif j > lim + j_prev or j == base.shape[0] - 1:
                fails = pd.concat([fails, check.iloc[i, :]], axis=1)
                j = j_prev
                added = True
            j += 1

    return base, fails

def combine_data(df, stars):
    id_error_stars = stars[stars["beatmap_id"] <= 0].sort_values("beatmap").reset_index(drop=True) #maps where peppy's data somehow fails

    normal_stars = stars[stars["beatmap_id"] > 1].reset_index(drop=True)
    
    df, normal_fails = combine_data_helper(normal_stars, df, ["beatmap_id", "id"])
    df, id_error_fails = combine_data_helper(id_error_stars, df, ["beatmap", "title_full"], lim=5)
    df, normal_fails_second_pass = combine_data_helper(normal_fails.T.reset_index(drop=True), df, ["beatmap", "title_full"], lim=200000)

    fails = pd.concat([id_error_fails, normal_fails_second_pass], axis=1).T.reset_index(drop=True)

    if fails.empty:
        print("no errors!!")
        return df
    
    for i in range(fails.shape[0]):
        print(fails.at[i, "beatmap_id"], fails.at[i, "beatmap"])
    print(fails.shape[0])
    return df


def writetoexcel(map_info):
    #output to excel with ExcelWriter 
    #https://www.geeksforgeeks.org/pandas/exporting-a-pandas-dataframe-to-an-excel-file/#
    print('ih')


if __name__ == '__main__':
    df = pd.read_csv("points.csv", sep="𛀁", engine="python", quoting=csv.QUOTE_NONE).sort_values("id")
    df["sr"] = -1.0 #will be filled in the combine_data function

    #defining a concactenated title to check against the sr output
    df["diffname"] = df["diffname"].fillna("")
    df["artist"] = df["artist"].fillna("unknown artist")
    df["title"] = df["title"].fillna("null")
    df["title_full"] = df["artist"]  + " - " + df["title"] + " (" + df["mapper"] + ") " + "[" + df["diffname"] + "]"
    df["title_full"] = titlecull(df["title_full"])

    split_df = [df[df["modCase"] == 0].reset_index(drop=True), df[df["modCase"] == 1].reset_index(drop=True), df[df["modCase"] == 2].reset_index(drop=True)]

    mod_strings = ["fl", "flhd", "flhdhr"]
    sheets = []

    for i in range(3): #loading map info from files (this took 7 hours)
        with open(f'stars{mod_strings[i]}.json', 'r', encoding='utf-8-sig') as file: #unordered info about the map
            stars_list = pd.DataFrame.from_dict(json.load(file)["results"])
            stars_list["attributes"] = pd.DataFrame.from_dict(stars_list["attributes"])
        
        stars_list = stars_list[stars_list["ruleset_id"] == 0].sort_values("beatmap_id") #aligning with df
        stars_list["beatmap_id"] = stars_list["beatmap_id"].fillna(1) #removing completely nan'd rows
        sheets.append(combine_data(split_df[i], stars_list))

    writetoexcel(sheets)