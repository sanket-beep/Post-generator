import os
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from googleapiclient.http import MediaFileUpload
import io

SCOPES = ['https://www.googleapis.com/auth/drive']

def authenticate_drive():

    creds = None

    if os.path.exists("token.pkl"):
        print("LOADING EXISTING TOKEN")

        with open("token.pkl", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:

        print("NEEDS LOGIN")

        if creds and creds.expired and creds.refresh_token:

            print("REFRESHING TOKEN")

            creds.refresh(Request())

        else:

            print("OPENING BROWSER LOGIN")

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )

            creds = flow.run_local_server(
                port=8080,
                open_browser=True
            )

        print("SAVING TOKEN")

        with open("token.pkl", "wb") as token:
            pickle.dump(creds, token)

    print("AUTH SUCCESS")

    return build(
        "drive",
        "v3",
        credentials=creds
    )

def list_files_in_folder(service, folder_id):
    query = f"'{folder_id}' in parents and trashed=false"

    results = service.files().list(
        q=query,
        pageSize=20,
        fields="files(id, name, mimeType)"
    ).execute()

    return results.get('files', [])

def download_google_doc(service, file_id):
    request = service.files().export_media(
        fileId=file_id,
        mimeType='text/plain'
    )

    file_stream = io.BytesIO()
    downloader = MediaIoBaseDownload(file_stream, request)

    done = False
    while not done:
        status, done = downloader.next_chunk()

    file_stream.seek(0)
    return file_stream.read().decode('utf-8')

def list_files_in_folder(service, folder_id):
    results = service.files().list(
        q=f"'{folder_id}' in parents and mimeType='application/vnd.google-apps.document'",
        fields="files(id, name)"
    ).execute()

    return results.get("files", [])

def move_file(service, file_id, new_folder_id):
    file = service.files().get(fileId=file_id, fields='parents').execute()
    previous_parents = ",".join(file.get('parents'))

    service.files().update(
        fileId=file_id,
        addParents=new_folder_id,
        removeParents=previous_parents,
        fields='id, parents'
    ).execute()
    
def create_drive_folder(service, folder_name, parent_folder_id):

    metadata = {
        "name": folder_name,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [parent_folder_id]
    }

    folder = service.files().create(
        body=metadata,
        fields="id"
    ).execute()

    return folder["id"]

def upload_to_drive(
    service,
    file_path,
    folder_id,
    mime_type="text/markdown"
):

    file_metadata = {
        "name": os.path.basename(file_path),
        "parents": [folder_id]
    }

    media = MediaFileUpload(
        file_path,
        mimetype=mime_type
    )

    file = service.files().create(
        body=file_metadata,
        media_body=media,
        fields="id"
    ).execute()

    return file["id"]

def get_files_from_folder(service, folder_id):
    
    query = (
        f"'{folder_id}' in parents "
        "and mimeType='application/vnd.google-apps.document' "
        "and trashed=false"
    )

    results = service.files().list(
        q=query,
        fields="files(id, name)"
    ).execute()

    return results.get("files", [])