from transformers import WhisperProcessor, WhisperForConditionalGeneration
import torch
import soundfile as sf
import torchaudio

# Automatically select GPU or CPU
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

# 1. Load model
model_id = "MediaTek-Research/Breeze-ASR-25"
processor = WhisperProcessor.from_pretrained(model_id)
model = WhisperForConditionalGeneration.from_pretrained(model_id).to(device)

# 2. Read audio file
audio_path = ".mp3"  # Please change this to your audio file path
audio, sr = sf.read(audio_path)

# Convert stereo to mono if needed
if len(audio.shape) > 1:
    print("Converting stereo to mono")
    audio = audio.mean(axis=1)

# 3. Resample to 16000 Hz if required
target_sr = 16000
if sr != target_sr:
    print(f"Resampling from {sr} to {target_sr}")
    audio_tensor = torch.tensor(audio, dtype=torch.float32)
    audio_tensor = torchaudio.functional.resample(audio_tensor, sr, target_sr)
    audio = audio_tensor.numpy()
    sr = target_sr

# 4. Prepare model input
inputs = processor(audio, sampling_rate=sr, return_tensors="pt")
input_features = inputs.input_features.to(device)

# 5. Inference
with torch.no_grad():
    generated_ids = model.generate(input_features)

# 6. Decode transcription
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
print("Transcription:", transcription)
