from flask import Flask, request, jsonify

app = Flask(__name__)

tasks = []
task_id = 1

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Task Management API is running yawar ali alvi",
        "version": "1.0"
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})

@app.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify(tasks)

@app.route("/tasks", methods=["POST"])
def create_task():
    global task_id
    data = request.get_json(silent=True)

    if not data or not data.get("title"):
        return jsonify({"error": "Title is required"}), 400

    task = {
        "id": task_id,
        "title": data["title"],
        "completed": False
    }

    tasks.append(task)
    task_id += 1

    return jsonify(task), 201

@app.route("/tasks/<int:id>", methods=["PUT"])
def update_task(id):
    data = request.get_json(silent=True) or {}

    for task in tasks:
        if task["id"] == id:
            task["completed"] = data.get("completed", task["completed"])
            return jsonify(task)

    return jsonify({"error": "Task not found"}), 404

@app.route("/tasks/<int:id>", methods=["DELETE"])
def delete_task(id):
    global tasks

    for task in tasks:
        if task["id"] == id:
            tasks.remove(task)
            return jsonify({"message": "Task deleted"})

    return jsonify({"error": "Task not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
