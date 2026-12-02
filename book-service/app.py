from flask import Flask

app = Flask(__name__)

@app.route("/books/1")
def get_book():
    return {
        "id": 1,
        "title": "Python Programming"
    }

app.run(port=5002)
