from drive_operations import authenticate_drive, list_files_in_folder, move_file
from post_generation_workflow import run_pipeline


POSTS_DIR = "Posts"
READY_FOLDER = "15Mi4TiMCG9c4dHm9itYliTlnQRTwhMXr"
POSTS_FOLDER = "1L8XKdNWhwm2RaswBiacyZ_satcCIGgj5"
POSTED_FOLDER = "1OwdhTjUe5NJ7Ol2yorP8gcq5oo-_7u7r"

def process_all_docs(service):
    
    files = list_files_in_folder(service, READY_FOLDER)

    if not files:
        print("No files to process")
        return

    for file in files:
        print(f"Processing: {file['name']}")

        # 1. Run pipeline
        result = run_pipeline(service, file)

        # 2. Move original doc to Posted folder
        move_file(service, file["id"], POSTED_FOLDER)

        print(f"Done: {file['name']}")
        
service = authenticate_drive()

process_all_docs(service)