import os
from google.cloud import storage

def upload_to_gcs(local_file_path: str, bucket_name: str, destination_blob_name: str) -> str:
    """
    Uploads a file to Google Cloud Storage and returns the public URL.
    """
    # Credentials are picked up from GOOGLE_APPLICATION_CREDENTIALS env var
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_filename(local_file_path)
    # blob.make_public()
    return blob.public_url