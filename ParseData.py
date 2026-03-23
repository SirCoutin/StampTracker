import pandas as pd
import SQL_Insert_Data as s
import re

countries = {"1": ["Brasil", "Brazil"],
             "2": ["Oldenburg"]}

# Region 1 = South_America
# Region 2 = German_States

regions = {"1": ["1"],
           "2": ["2"]}

pattern = re.compile(
    r'\b(?:Mi(?:\.?\s*Nr\.?)?|Michel|Sc|Scott)\s*#?\s*(\d+\s*[A-Z]?)',
    re.IGNORECASE
)

def parse_data(records):
    try:
        df = pd.DataFrame(records)
        
        df['country'] = df['title'].apply(lambda x: detect_country(x, countries))
        df['region'] = df["country"].apply(lambda x: detect_region(x, regions))
        df['stamp_catalogue_nr'] = df["title"].apply(lambda x: detect_cat_num(x, pattern))
        
        print(df)
        
        return s.insert_data(df.to_dict(orient='records'))
    except:
        print("Items previously added to DB, moving on to next.")
    
def detect_country(title, countries):
    for country, keywords in countries.items():
        for keyword in keywords:
            if keyword.lower() in title.lower():
                return int(country)
    return "Unknown" 

def detect_region(country, regions):
    country = str(country)
    for region, keywords in regions.items():
        for keyword in keywords:
            if keyword in country:
                return int(region)
    return "Unknown"

def detect_cat_num(title, pattern):
    match = pattern.findall(title)
    if match:
        print("Matches:", match)
        return match[0]
    else:
        return "Unknown"