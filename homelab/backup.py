"""Mirror completed Prowlarr ZIP backups into its own private RGW bucket."""
import os
import time
import zipfile
from pathlib import Path
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError, BotoCoreError

root = Path("/config/Backups")
api = boto3.client("s3", endpoint_url=os.environ["S3_ENDPOINT"], config=Config(s3={"addressing_style":"path"}))
while True:
    for file in root.glob("**/*.zip"):
        try:
            if not file.resolve().is_relative_to(root) or time.time() - file.stat().st_mtime < 120:
                continue
            target = dict(Bucket=os.environ["BUCKET"], Key="backups/" + file.relative_to(root).as_posix())
            try:
                api.head_object(**target)
                continue
            except ClientError as error:
                if error.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
                    raise
            with zipfile.ZipFile(file) as archive:
                if archive.testzip():
                    continue
            with file.open("rb") as stream:
                api.put_object(**target, Body=stream, IfNoneMatch="*")
        except (ClientError, BotoCoreError, OSError, zipfile.BadZipFile):
            print("Backup unavailable, retrying next pass", flush=True)
    time.sleep(600)
