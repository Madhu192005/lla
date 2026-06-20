import os
from google.cloud import storage

def download_model_from_gcs(bucket_name, source_folder, destination_folder):
    """Downloads model artifacts from GCS bucket."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    
    blobs = bucket.list_blobs(prefix=source_folder)
    
    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)
        
    for blob in blobs:
        if blob.name.endswith("/"):
            continue
        # Get relative path
        rel_path = os.path.relpath(blob.name, source_folder)
        dest_path = os.path.join(destination_folder, rel_path)
        
        dest_dir = os.path.dirname(dest_path)
        if not os.path.exists(dest_dir):
            os.makedirs(dest_dir)
            
        print(f"Downloading {blob.name} to {dest_path}...")
        blob.download_to_filename(dest_path)

def upload_model_to_gcs(bucket_name, source_folder, target_folder):
    """Uploads model artifacts to GCS bucket."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    
    for root, _, files in os.walk(source_folder):
        for file in files:
            local_path = os.path.join(root, file)
            rel_path = os.path.relpath(local_path, source_folder)
            blob_path = os.path.join(target_folder, rel_path).replace("\\", "/")
            
            blob = bucket.blob(blob_path)
            print(f"Uploading {local_path} to gs://{bucket_name}/{blob_path}...")
            blob.upload_from_filename(local_path)
