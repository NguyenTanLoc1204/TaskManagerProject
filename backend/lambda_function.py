import json
import boto3
import uuid
import os
from datetime import datetime
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

# ===== DynamoDB connection =====
endpoint = os.environ.get('DYNAMODB_ENDPOINT')

if endpoint:
    dynamodb = boto3.resource(
        'dynamodb',
        endpoint_url=endpoint,
        region_name='ap-southeast-1',
        aws_access_key_id='DUMMY',
        aws_secret_access_key='DUMMY'
    )
else:
    dynamodb = boto3.resource('dynamodb', region_name='ap-southeast-1')

table = dynamodb.Table('Tasks')


# ===== Response helper =====
def build_response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Access-Control-Allow-Origin': '*',
            'Content-Type': 'application/json'
        },
        'body': json.dumps(body)
    }


# ===== GET TASKS =====
def getTasks(event, context):
    try:
        query_params = event.get('queryStringParameters') or {}
        user_id = query_params.get('userId', 'USER_123')

        response = table.query(
            IndexName='userId-index',
            KeyConditionExpression=Key('userId').eq(user_id)
        )

        return build_response(200, response.get('Items', []))

    except Exception as e:
        return build_response(500, {'error': str(e)})


# ===== CREATE TASK =====
def createTask(event, context):
    try:
        body = json.loads(event.get('body', '{}'))

        title = body.get('title')
        if not title:
            return build_response(400, {'message': 'Thiếu title'})

        item = {
            'taskId': str(uuid.uuid4()),
            'userId': body.get('userId', 'USER_123'),
            'title': title,
            'description': body.get('description', ''),
            'priority': body.get('priority', 'Low'),
            'dueDate': body.get('dueDate', ''),
            'createdAt': datetime.utcnow().isoformat()
        }

        table.put_item(Item=item)

        return build_response(200, {
            'message': 'Created',
            'task': item
        })

    except Exception as e:
        return build_response(500, {'error': str(e)})


# ===== UPDATE TASK =====
def updateTask(event, context):
    try:
        path_params = event.get('pathParameters') or {}
        task_id = path_params.get('id')

        if not task_id:
            return build_response(400, {'message': 'Missing taskId'})

        body = json.loads(event.get('body', '{}'))

        if 'status' not in body:
            return build_response(400, {'message': 'Missing status'})

        response = table.update_item(
            Key={'taskId': task_id},
            UpdateExpression="SET #status = :s",
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={':s': body['status']},
            ReturnValues="ALL_NEW"
        )

        return build_response(200, response.get('Attributes'))

    except Exception as e:
        return build_response(500, {'error': str(e)})


# ===== DELETE TASK =====
def deleteTask(event, context):
    try:
        path_params = event.get('pathParameters') or {}
        task_id = path_params.get('id')

        if not task_id:
            return build_response(400, {'message': 'Missing taskId'})

        table.delete_item(
            Key={'taskId': task_id},
            ConditionExpression="attribute_exists(taskId)"
        )

        return build_response(200, {'message': 'Deleted'})

    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return build_response(404, {'message': 'Task not found'})
        return build_response(500, {'error': str(e)})

    except Exception as e:
        return build_response(500, {'error': str(e)})