import os

# Set the path to the folder you want to check
FOLDER_PATH = r"D:\Nivetha\Mini Project  2\MP-2\backend\dataset"

print(f"Checking files in: {FOLDER_PATH}\n")

empty_files = []
for root, dirs, files in os.walk(FOLDER_PATH):
    for file in files:
        file_path = os.path.join(root, file)
        size = os.path.getsize(file_path)
        if size == 0:
            empty_files.append(file_path)
            print(f"EMPTY: {file_path}")
        else:
            print(f"OK   : {file_path} ({size} bytes)")

if not empty_files:
    print("\nAll files have content. No empty files found.")
else:
    print(f"\nFound {len(empty_files)} empty file(s). Please re-save or remove them.")
