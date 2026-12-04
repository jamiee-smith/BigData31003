
// display a set of lottery numbers
function displayBalls(containerId, numbers, specialBall, specialClass) {

    const container = document.getElementById(containerId);

    container.innerHTML = "";

    // create the five white balls
    numbers.forEach(number => {

        const ball = document.createElement("div");

        ball.className = "ball";
        ball.textContent = String(number).padStart(2, "0");

        container.appendChild(ball);
    });

    // create the special ball
    const ball = document.createElement("div");

    ball.className = "ball " + specialClass;
    ball.textContent = String(specialBall).padStart(2, "0");

    container.appendChild(ball);
}


// retrieve the latest lottery data
async function loadDashboard() {

    const status = document.getElementById("data-status");

    try {

        const response = await fetch("/api/latest");

        if (!response.ok) {
            throw new Error("Unable to retrieve lottery data");
        }

        const data = await response.json();

        const mega = data.mega_millions;
        const power = data.powerball;

        // update summary statistics
        document.getElementById("mega-count").textContent =
            mega.total_drawings.toLocaleString();

        document.getElementById("powerball-count").textContent =
            power.total_drawings.toLocaleString();

        document.getElementById("total-drawings").textContent =
            (mega.total_drawings + power.total_drawings)
            .toLocaleString();

        // update drawing dates
        document.getElementById("mega-date").textContent =
            "Drawing date: " + mega.date;

        document.getElementById("powerball-date").textContent =
            "Drawing date: " + power.date;

        // display mega millions numbers
        displayBalls(
            "mega-numbers",
            mega.numbers,
            mega.special_ball,
            "mega-ball"
        );

        // display powerball numbers
        displayBalls(
            "powerball-numbers",
            power.numbers,
            power.special_ball,
            "power-ball"
        );

        status.textContent =
            "Displaying the latest available dataset results.";

    } catch (error) {

        console.error("Error loading dashboard:", error);

        status.textContent =
            "Lottery data is temporarily unavailable.";
    }
}


// run when the page loads
document.addEventListener("DOMContentLoaded", () => {

    if (document.getElementById("total-drawings")) {
        loadDashboard();
    }

});
