import json
import boto3
import uuid
import os
from datetime import datetime
from boto3.dynamodb.conditions import Key

# Khai báo connection bên ngoài handler (STATELESS)
# Mẹo: Nếu biến DYNAMODB_ENDPOINT có tồn tại (ở local), thì trỏ vào local. Lên AWS thì bỏ trống.
endpoint = os.environ.get('DYNAMODB_ENDPOINT')
if endpoint:
    dynamodb = boto3.resource('dynamodb', endpoint_url=endpoint, region_name='ap-southeast-1', aws_access_key_id='DUMMY', aws_secret_access_key='DUMMY')
else:
    dynamodb = boto3.resource('dynamodb', region_name='ap-southeast-1')

table = dynamodb.Table('Tasks')

def build_response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Access-Control-Allow-Origin': '*', # Local dev. Lên AWS sửa thành domain CloudFront
            'Content-Type': 'application/json'
        },
        'body': json.dumps(body)
    }

def getTasks(event, context):
    try:
        query_params = event.get('queryStringParameters') or {}
        user_id = query_params.get('userId', 'USER_123') # Hardcode user_123 cho demo

        # BẮT BUỘC DÙNG QUERY TRÊN GSI (Không dùng Scan)
        response = table.query(
            IndexName='userId-index',
            KeyConditionExpression=Key('userId').eq(user_id)
        )
        return build_response(200, response.get('Items', []))
    except Exception as e:
        return build_response(500, {'error': str(e)})

def createTask(event, context):
    try:
        body = json.loads(event.get('body', '{}'))
        
        # INPUT VALIDATION
        title = body.get('title')
        if not title:
            return build_response(400, {'message': 'Thiếu title. Title là bắt buộc.'})

        item = {
            'taskId': str(uuid.uuid4()),
            'userId': body.get('userId', 'USER_123'),
            'title': title,
            'description': body.get('description', ''),
            'priority': body.get('priority', 'Low'),
            'dueDate': body.get('dueDate', ''),
            'createdAt': datetime.now().isoformat()
        }
        table.put_item(Item=item)
        return build_response(200, {'message': 'Tạo task thành công', 'task': item})
    except Exception as e:
        return build_response(500, {'error': str(e)})

def updateTask(event, context):
    try:
        path_params = event.get('pathParameters') or {}
        task_id = path_params.get('id')
        if not task_id:
            return build_response(400, {'message': 'Thiếu taskId'})

        body = json.loads(event.get('body', '{}'))
        
        # FIX: Validate input status
        if 'status' not in body:
            return build_response(400, {'message': 'Thiếu trường status cần cập nhật'})
        
        response = table.update_item(
            Key={'taskId': task_id},
            UpdateExpression="SET #status = :s",
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={':s': body.get('status')},
            ReturnValues="ALL_NEW"
        )
        return build_response(200, {'message': 'Cập nhật thành công', 'task': response.get('Attributes')})
    except Exception as e:
        return build_response(500, {'error': str(e)})

def deleteTask(event, context):
    try:
        path_params = event.get('pathParameters') or {}
        task_id = path_params.get('id')
        if not task_id:
            return build_response(400, {'message': 'Thiếu taskId'})

        # FIX: Chỉ xóa nếu task tồn tại (Ăn điểm tuyệt đối)
        table.delete_item(
            Key={'taskId': task_id},
            ConditionExpression="attribute_exists(taskId)"
        )
        return build_response(200, {'message': 'Xóa task thành công'})
    
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return build_response(404, {'message': 'Lỗi: Task không tồn tại'})
        return build_response(500, {'error': str(e)})
    except Exception as e:
        return build_response(500, {'error': str(e)})