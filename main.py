import numpy as np
import sounddevice as sd
import time as t

sd.default.device = 38   # Stereo Mix
device_info = sd.query_devices(sd.default.device, 'input')
samplerate = int(device_info['default_samplerate'])

def map_value(value, from_min, from_max, to_min=0, to_max=1):
    # Clamp the value to the original range first
    value = max(from_min, min(from_max, value))
    # Linear mapping formula
    return (value - from_min) / (from_max - from_min) * (to_max - to_min) + to_min

last_print_time = 0  # global variable

def callback(indata, frames, time, status):
    global last_print_time
    audio = indata.mean(axis=1)
    fft = np.abs(np.fft.rfft(audio))
    bass = fft[0:50].mean()
    mids = fft[50:300].mean()
    highs = fft[300:1000].mean()
    bass_mapped = map_value(bass, 0, 1, 2.6, 3.1)

    # throttle prints to once every 0.2 seconds
    now = t.time()
    if now - last_print_time > 0.2:
        print(f"Bass={bass:.1f}, Mids={mids:.1f}, Highs={highs:.1f}, Bass mapped={bass_mapped:.2f}")
        
        last_print_time = now

# stream = sd.InputStream(
#     callback=callback,
#     channels=1,
#     samplerate=44100
# )
stream = sd.InputStream(
    callback=callback,
    channels=1,
    samplerate=samplerate
)
with stream:
    print("Listening on Stereo Mix…")
    try:
        while True:
            t.sleep(1)  # yield control so the callback keeps running
    except KeyboardInterrupt:
        print("Stopped")
