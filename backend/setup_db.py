import boto3

def create_table():
    # Trỏ vào DynamoDB Local
    dynamodb = boto3.client('dynamodb', endpoint_url='http://localhost:8000', 
                            region_name='ap-southeast-1', 
                            aws_access_key_id='DUMMY', aws_secret_access_key='DUMMY')

    try:
        response = dynamodb.create_table(
            TableName='Tasks',
            KeySchema=[
                {'AttributeName': 'taskId', 'KeyType': 'HASH'}  # Partition Key chính
            ],
            AttributeDefinitions=[
                {'AttributeName': 'taskId', 'AttributeType': 'S'},
                {'AttributeName': 'userId', 'AttributeType': 'S'}
            ],
            GlobalSecondaryIndexes=[
                {
                    'IndexName': 'userId-index',
                    'KeySchema': [{'AttributeName': 'userId', 'KeyType': 'HASH'}], # PK của GSI
                    'Projection': {'ProjectionType': 'ALL'},
                    'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
                }
            ],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        )
        print("Đang tạo bảng Tasks...")
        
        # Chờ bảng tạo xong
        waiter = dynamodb.get_waiter('table_exists')
        waiter.wait(TableName='Tasks')
        print("Tạo bảng thành công! Đã có GSI userId-index.")
        
    except Exception as e:
        print(f"Lỗi hoặc bảng đã tồn tại: {e}")

if __name__ == '__main__':
    create_table()