import json
from pathlib import Path

from flask import *

app = Flask(__name__)

data = Path(__file__).parent / "data.json"


def save(graph):
    data.write_text(json.dumps(graph), encoding="utf-8")


def load():
    if not data.exists():
        return {"nodes": [], "edges": []}
    return json.loads(data.read_text(encoding="utf-8"))

def add_node(label, friends=None):
    graph = load()

    max_id = -1
    for node in graph["nodes"]:
        if node["id"] > max_id:
            max_id = node["id"]

    node_id = max_id + 1

    graph["nodes"].append({"id": node_id, "label": label})

    for friend_id in friends or []:
        graph["edges"].append({"from": node_id, "to": friend_id})

    save(graph)
    return graph

def delete_node(node_id):
    graph = load()
    for node in graph["nodes"]:
        if node["id"] == node_id:
            graph["nodes"].remove(node)
            break

    for edge in graph["edges"]:

        if edge["from"] == node_id:
            graph["edges"].remove(edge)

        if edge["to"] == node_id:
            graph["edges"].remove(edge)

    save(graph)
    return graph


@app.route("/")
def home():
    return redirect(url_for("graph"))

@app.route("/graph")
def graph():
    graph = load()
    return render_template("graph.html", graph=graph)

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":

        name = request.form["name"]
        friends = []

        for f in request.form.getlist("friends"):
            friends.append(int(f))

        add_node(name, friends)

        return redirect(url_for("graph"))
    
    return render_template("add.html", people=load()["nodes"])

@app.route("/delete", methods=["GET", "POST"])
def delete():
    if request.method == "POST":

        delete = []

        for f in request.form.getlist("delete"):
            delete.append(int(f))

        for d in delete:
            delete_node(d)

        return redirect(url_for("graph"))
    return render_template("delete.html", people=load()["nodes"])

if __name__ == "__main__":
    app.run(debug=True)
