import urllib.request

url = "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
file_path = "models/shape_predictor_68_face_landmarks.dat.bz2"

print("Downloading model file...")
urllib.request.urlretrieve(url, file_path)

import bz2, shutil

# Extracting the file
with bz2.BZ2File(file_path) as fr, open("models/shape_predictor_68_face_landmarks.dat", "wb") as fw:
    shutil.copyfileobj(fr, fw)

print("Model downloaded and extracted successfully!")