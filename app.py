
from flask import Flask, jsonify, render_template
from lottery_data import load_data
import pandas as pd

# initialize the web application
app = Flask(__name__)

# supported lottery games
GAMES = {
    "mega_millions": "Mega Millions",
    "powerball": "Powerball"
}

# white ball columns
BALL_COLUMNS = [
    "ball_1",
    "ball_2",
    "ball_3",
    "ball_4",
    "ball_5"
]


# home page
@app.route("/")
def home():
    return "Welcome to LuckyCloud!"


# retrieve the latest drawing for each lottery
@app.route("/api/latest")
def latest_results():

    results = {}

    for game in GAMES:

        df = load_data(game)
        latest = df.iloc[0]

        results[game] = {
            "name": GAMES[game],
            "date": latest["draw_date"].strftime("%Y-%m-%d"),
            "numbers": [
                int(latest[col]) for col in BALL_COLUMNS
            ],
            "special_ball": int(latest["special_ball"]),
            "total_drawings": len(df)
        }

    return jsonify(results)


# retrieve historical drawing records
@app.route("/api/history/<game>")
def history(game):

    if game not in GAMES:
        return jsonify({"error": "Invalid lottery"}), 404

    df = load_data(game)

    df["draw_date"] = df["draw_date"].dt.strftime("%Y-%m-%d")

    columns = [
        "draw_date",
        *BALL_COLUMNS,
        "special_ball"
    ]

    return jsonify(
        df[columns].to_dict(orient="records")
    )


# calculate historical number frequencies
@app.route("/api/frequency/<game>")
def frequency(game):

    if game not in GAMES:
        return jsonify({"error": "Invalid lottery"}), 404

    df = load_data(game)

    # combine all five white ball columns
    white_balls = df[BALL_COLUMNS].stack()

    # count how often each number appears
    white_counts = white_balls.value_counts().sort_index()

    special_counts = (
        df["special_ball"].value_counts().sort_index()
    )

    return jsonify({
        "game": GAMES[game],
        "total_drawings": len(df),
        "white_balls": {
            str(k): int(v)
            for k, v in white_counts.items()
        },
        "special_balls": {
            str(k): int(v)
            for k, v in special_counts.items()
        }
    })


# run the application locally
if __name__ == "__main__":
    app.run(port=5001, debug=True)
