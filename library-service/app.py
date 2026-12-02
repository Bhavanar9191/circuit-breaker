from flask import Flask
import requests
import time

app = Flask(__name__)

BOOK_SERVICE = "http://localhost:5002"

failure_count = 0
failure_threshold = 3

circuit_state = "CLOSED"

open_time = None
timeout = 10


def call_book_service():

    global failure_count
    global circuit_state
    global open_time

    # OPEN state
    if circuit_state == "OPEN":

        if time.time() - open_time < timeout:
            return {
                "error": "Circuit is OPEN. Book Service is unavailable."
            }, 503

        else:
            circuit_state = "HALF-OPEN"

    try:

        response = requests.get(
            f"{BOOK_SERVICE}/books/1",
            timeout=2
        )

        if response.status_code == 200:

            failure_count = 0
            circuit_state = "CLOSED"

            return response.json(), 200

        else:
            raise Exception("Service failure")

    except Exception:

        failure_count += 1

        if failure_count >= failure_threshold:
            circuit_state = "OPEN"
            open_time = time.time()

        return {
            "error": "Book Service failed",
            "circuit_state": circuit_state,
            "failure_count": failure_count
        }, 503


@app.route("/borrow")
def borrow():

    book, status = call_book_service()

    return {
        "book": book,
        "circuit_state": circuit_state
    }, status


if __name__ == "__main__":
    app.run(port=5003)