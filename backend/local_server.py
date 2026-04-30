from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json

# Trỏ env tới DynamoDB local
os.environ['DYNAMODB_ENDPOINT'] = 'http://dynamodb:8000'
import lambda_function

app = Flask(__name__)
CORS(app) # Fix CORS local

def format_event(req, path_params=None):
    return {
        'queryStringParameters': dict(req.args),
        'body': req.get_data(as_text=True),
        'pathParameters': path_params or {}
    }

@app.route('/tasks', methods=['GET'])
def get_tasks():
    response = lambda_function.getTasks(format_event(request), None)
    return jsonify(json.loads(response['body'])), response['statusCode']

@app.route('/tasks', methods=['POST'])
def create_task():
    response = lambda_function.createTask(format_event(request), None)
    return jsonify(json.loads(response['body'])), response['statusCode']

@app.route('/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    response = lambda_function.updateTask(format_event(request, {'id': task_id}), None)
    return jsonify(json.loads(response['body'])), response['statusCode']

@app.route('/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    response = lambda_function.deleteTask(format_event(request, {'id': task_id}), None)
    return jsonify(json.loads(response['body'])), response['statusCode']

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)