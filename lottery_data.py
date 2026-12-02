
import pandas as pd
import requests
from io import StringIO
from time import time

# official lottery data sources
URLS = {
    "mega_millions": "https://data.ny.gov/resource/5xaw-6ayf.csv",
    "powerball": "https://data.ny.gov/resource/d6yy-54nr.csv"
}

# store downloaded data temporarily
cache = {}
CACHE_DURATION = 3600


def load_data(game):

    # check if the data was downloaded within the last hour
    if game in cache:
        if time() - cache[game]["time"] < CACHE_DURATION:
            return cache[game]["data"].copy()

    # download the most recent available data
    try:
        response = requests.get(
            URLS[game],
            params={
                "$limit": 50000,
                "$order": "draw_date DESC"
            },
            timeout=30
        )

        response.raise_for_status()

    except requests.RequestException:
        if game in cache:
            return cache[game]["data"].copy()
        raise

    # convert csv into a dataframe
    df = pd.read_csv(StringIO(response.text))

    # convert drawing dates
    df["draw_date"] = pd.to_datetime(df["draw_date"])

    # separate the winning numbers
    numbers = df["winning_numbers"].str.split(expand=True)

    # create individual columns for white balls
    for i in range(5):
        df[f"ball_{i + 1}"] = numbers[i].astype(int)

    # separate the special ball
    if game == "powerball":
        df["special_ball"] = numbers[5].astype(int)
    else:
        df["special_ball"] = df["mega_ball"].astype(int)

    # sort from newest to oldest
    df = df.sort_values(
        "draw_date",
        ascending=False
    ).reset_index(drop=True)

    # save the data in the cache
    cache[game] = {
        "time": time(),
        "data": df.copy()
    }

    return df


# test the data collection
if __name__ == "__main__":

    mega = load_data("mega_millions")
    powerball = load_data("powerball")

    print("\nMEGA MILLIONS")
    print(mega.head())
    print("Total drawings:", len(mega))
    print("Latest drawing:", mega["draw_date"].max())

    print("\nPOWERBALL")
    print(powerball.head())
    print("Total drawings:", len(powerball))
    print("Latest drawing:", powerball["draw_date"].max())
