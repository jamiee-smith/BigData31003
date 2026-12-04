from collections import Counter

from flask import Flask, jsonify, render_template, request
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
    return render_template("index.html")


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


# historical number checker
@app.route("/number-checker")
def number_checker():

    results = {}
    error = None

    # retrieve numbers entered by the user
    numbers_input = request.args.getlist("ball")
    special_input = request.args.get("special", "").strip()

    searched = bool(numbers_input)
    special_ball = None

    if searched:

        try:

            # convert user input into integers
            selected = sorted([int(n) for n in numbers_input])

            # validate the selected numbers
            if len(selected) != 5:
                raise ValueError("Enter exactly five white balls.")

            if len(set(selected)) != 5:
                raise ValueError("White balls must be unique.")

            if not all(1 <= n <= 99 for n in selected):
                raise ValueError("Enter numbers between 1 and 99.")

            # retrieve optional special ball
            if special_input:
                special_ball = int(special_input)

                if not 1 <= special_ball <= 99:
                    raise ValueError("Invalid special ball.")

            # search both lottery datasets
            for game in GAMES:

                df = load_data(game)

                # compare historical white ball combinations
                mask = df[BALL_COLUMNS].apply(
                    lambda row: sorted(row.tolist()) == selected,
                    axis=1
                )

                matches = df.loc[mask].copy()

                # calculate exact six-number matches
                exact_count = None

                if special_ball is not None:
                    exact_count = int(
                        (matches["special_ball"] == special_ball).sum()
                    )

                # format the dates
                matches["draw_date"] = (
                    matches["draw_date"].dt.strftime("%Y-%m-%d")
                )

                # store the search results
                results[game] = {
                    "name": GAMES[game],
                    "white_matches": len(matches),
                    "exact_matches": exact_count,
                    "drawings": matches[
                        ["draw_date", *BALL_COLUMNS, "special_ball"]
                    ].to_dict(orient="records")
                }

        except ValueError as e:
            error = str(e)

    return render_template(
        "number_checker.html",
        results=results,
        error=error,
        searched=searched,
        numbers_input=numbers_input,
        special_input=special_input,
        special_ball=special_ball
    )


# lottery number leaderboard
@app.route("/leaderboard")
def leaderboard():

    period = request.args.get("period", "all")

    # validate the selected time period
    if period not in ["all", "1", "5"]:
        period = "all"

    results = {}

    for game in GAMES:

        df = load_data(game)

        # filter the data by time period
        if period != "all":

            cutoff = (
                pd.Timestamp.today().normalize()
                - pd.DateOffset(years=int(period))
            )

            df = df[df["draw_date"] >= cutoff].copy()

        # combine all five white ball columns
        white_balls = df[BALL_COLUMNS].stack()

        # calculate white ball frequencies
        white_counts = white_balls.value_counts()

        # calculate special ball frequencies
        special_counts = df["special_ball"].value_counts()

        # most frequently drawn white balls
        most_common = white_counts.sort_values(
            ascending=False
        ).head(10)

        # least frequently drawn white balls
        least_common = white_counts.sort_values(
            ascending=True
        ).head(10)

        # most frequently drawn special balls
        special_leaders = special_counts.sort_values(
            ascending=False
        ).head(10)

        # create five-number combinations
        combinations = [
            tuple(sorted(row))
            for row in df[BALL_COLUMNS].itertuples(
                index=False,
                name=None
            )
        ]

        # count repeated five-number combinations
        combination_counts = Counter(combinations)

        repeated_five = [
            (numbers, count)
            for numbers, count
            in combination_counts.most_common(10)
            if count > 1
        ]

        # create six-number combinations
        full_combinations = [
            tuple(sorted(row[:5])) + (row[5],)
            for row in df[
                BALL_COLUMNS + ["special_ball"]
            ].itertuples(index=False, name=None)
        ]

        # count repeated six-number combinations
        full_counts = Counter(full_combinations)

        repeated_six = [
            (numbers, count)
            for numbers, count
            in full_counts.most_common(10)
            if count > 1
        ]

        # store all results
        results[game] = {
            "name": GAMES[game],
            "total_drawings": len(df),
            "most_common": most_common.to_dict(),
            "least_common": least_common.to_dict(),
            "special_leaders": special_leaders.to_dict(),
            "repeated_five": repeated_five,
            "repeated_six": repeated_six
        }

    return render_template(
        "leaderboard.html",
        results=results,
        period=period
    )



# compare historical drawings across both lotteries
@app.route("/crossover")
def crossover():

    # load both lottery datasets
    mega = load_data("mega_millions")
    power = load_data("powerball")

    # create a dictionary of historical combinations
    def build_combinations(df):

        combinations = {}

        for _, row in df.iterrows():

            numbers = tuple(
                sorted(int(row[col]) for col in BALL_COLUMNS)
            )

            drawing = {
                "date": row["draw_date"].strftime("%Y-%m-%d"),
                "special_ball": int(row["special_ball"])
            }

            combinations.setdefault(numbers, []).append(drawing)

        return combinations

    mega_combinations = build_combinations(mega)
    power_combinations = build_combinations(power)

    # identify shared five-ball combinations
    shared_combinations = (
        set(mega_combinations.keys())
        & set(power_combinations.keys())
    )

    five_matches = []
    six_matches = []

    for numbers in sorted(shared_combinations):

        mega_drawings = mega_combinations[numbers]
        power_drawings = power_combinations[numbers]

        five_matches.append({
            "numbers": numbers,
            "mega_drawings": mega_drawings,
            "power_drawings": power_drawings
        })

        # identify identical special balls
        mega_special = {
            draw["special_ball"] for draw in mega_drawings
        }

        power_special = {
            draw["special_ball"] for draw in power_drawings
        }

        shared_special = mega_special & power_special

        # store exact six-number matches
        for special in sorted(shared_special):

            six_matches.append({
                "numbers": numbers,
                "special_ball": special,
                "mega_drawings": [
                    draw for draw in mega_drawings
                    if draw["special_ball"] == special
                ],
                "power_drawings": [
                    draw for draw in power_drawings
                    if draw["special_ball"] == special
                ]
            })

    # calculate individual white ball frequencies
    mega_counts = mega[BALL_COLUMNS].stack().value_counts()
    power_counts = power[BALL_COLUMNS].stack().value_counts()

    # find individual numbers drawn in both lotteries
    shared_numbers = (
        set(mega_counts.index)
        & set(power_counts.index)
    )

    individual_matches = []

    for number in sorted(shared_numbers):

        individual_matches.append({
            "number": int(number),
            "mega_count": int(mega_counts[number]),
            "power_count": int(power_counts[number]),
            "total": int(
                mega_counts[number] + power_counts[number]
            )
        })

    # rank shared numbers by combined frequency
    individual_matches.sort(
        key=lambda x: x["total"],
        reverse=True
    )

    return render_template(
        "crossover.html",
        five_matches=five_matches,
        six_matches=six_matches,
        individual_matches=individual_matches
    )


# run the application locally
if __name__ == "__main__":
    app.run(port=5001, debug=True)
