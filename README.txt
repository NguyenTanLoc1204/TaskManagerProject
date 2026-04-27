# Serverless Task Manager (Project 2 - Zero Cost Architecture)

## 1. Project Overview
Ứng dụng Task Manager được thiết kế dựa trên kiến trúc 100% Serverless của AWS. 
Hệ thống tuân thủ nghiêm ngặt các tiêu chuẩn về:
- **Zero-Cost:** Không sử dụng EC2, NAT Gateway.
- **Defense in Depth:** Lưu trữ Frontend trên S3 Private, bảo vệ qua CloudFront OAC.
- **Private Networking:** Backend Lambda giao tiếp với DynamoDB hoàn toàn qua AWS Private Backbone (VPC Gateway Endpoint).

## 2. Architecture Summary
- **Frontend:** HTML/CSS/JS thuần, host trên Amazon S3 (Block Public Access) + CloudFront (OAC).
- **Backend API:** Amazon API Gateway (REST API) + AWS Lambda (Python 3.12).
- **Database:** Amazon DynamoDB (Partition Key: `taskId`, GSI: `userId-index`).
- **Networking:** Custom VPC, 2 Private Subnets (Multi-AZ), VPC Gateway Endpoint for DynamoDB.
- **Security:** IAM Least Privilege Roles, Security Group (Outbound 443 to Prefix List only).

## 3. Local Setup Guide
Để chạy ứng dụng trên môi trường Local:
1. Yêu cầu: Đã cài đặt `Docker` và `Python 3.x`.
2. Khởi chạy DynamoDB Local: `docker run -p 8000:8000 amazon/dynamodb-local`
3. Cài đặt thư viện: `pip install -r backend/requirements.txt`
4. Khởi tạo DB: Chạy `python backend/setup_db.py`
5. Khởi chạy Local Server: Chạy `python backend/local_server.py`
6. Mở file `frontend/index.html` trên trình duyệt.

## 4. Deployment Guide (AWS)
1. **Infra:** Tạo DynamoDB Table/GSI, Custom VPC, Private Subnets, và VPC Endpoint.
2. **Lambda:** Nén file `lambda_function.py`, upload lên Lambda. Gắn VpcConfig và IAM Role. Cập nhật `Reserved Concurrency = 50`.
3. **API Gateway:** Deploy REST API (Stage `prod`). Cấu hình Throttling (100/50) và CORS.
4. **Frontend:** Cập nhật biến `API_URL` trong `app.js`. Upload lên S3 Private. Cấu hình CloudFront OAC và update Bucket Policy.

## 5. API Endpoints
Base URL: `https://<api-id>.execute-api.ap-southeast-1.amazonaws.com/prod`
- `GET /tasks?userId={id}`: Truy xuất danh sách task (Dùng Query GSI).
- `POST /tasks`: Tạo task mới (Body requires `title`).
- `PUT /tasks/{id}`: Cập nhật trạng thái task (Body requires `status`).
- `DELETE /tasks/{id}`: Xóa task.