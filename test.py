sound_path = r"D:\driver_drowsiness\static\alert.wav"
threading.Thread(target=lambda: playsound.playsound(sound_path)).start()

