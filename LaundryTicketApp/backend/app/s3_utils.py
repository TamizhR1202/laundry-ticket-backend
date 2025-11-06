import boto3
import os
from botocore.exceptions import ClientError

S3_BUCKET = "your-laundry-app-bucket"
s3 = boto3.client("s3")

def upload_fileobj(fileobj, key):
    try:
        s3.upload_fileobj(fileobj, S3_BUCKET, key)
        return True
    except ClientError as e:
        print("S3 upload error:", e)
        return False

def download_to_file(key, path):
    s3.download_file(S3_BUCKET, key, path)
 
