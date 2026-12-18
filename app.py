
import gradio as gr
from pydub import AudioSegment
from pydub.silence import split_on_silence
import tempfile
import os

def clean_audio(audio_path, silence_duration, silence_level, keep_time):
    if not audio_path:
        raise gr.Error("Please upload an audio file.")

    audio = AudioSegment.from_file(audio_path)

    if audio.dBFS == float("-inf"):
        raise gr.Error("The audio is empty or silent.")

    chunks = split_on_silence(
        audio,
        min_silence_len=int(silence_duration),
        silence_thresh=audio.dBFS - int(silence_level),
        keep_silence=int(keep_time)
    )

    if not chunks:
        cleaned = audio
    else:
        cleaned = chunks[0]
        for chunk in chunks[1:]:
            cleaned += chunk

    output = tempfile.NamedTemporaryFile(
        suffix=".wav", delete=False
    )
    output.close()

    cleaned.export(output.name, format="wav")

    return output.name


with gr.Blocks(title="DRAVOU Audio Cleaner") as app:
    gr.Markdown("# 🎙️ DRAVOU Audio Cleaner")
    gr.Markdown("Clean your voice recordings automatically.")

    audio_input = gr.Audio(
        sources=["upload"],
        type="filepath",
        label="Upload your voice recording"
    )

    silence_duration = gr.Slider(
        300, 2000, value=700, step=100,
        label="Minimum silence duration (ms)"
    )

    silence_level = gr.Slider(
        5, 30, value=16, step=1,
        label="Silence sensitivity (dB)"
    )

    keep_time = gr.Slider(
        50, 500, value=150, step=50,
        label="Keep natural pauses (ms)"
    )

    clean_button = gr.Button("Clean My Audio", variant="primary")

    audio_output = gr.Audio(
        type="filepath",
        label="Cleaned Audio"
    )

    clean_button.click(
        fn=clean_audio,
        inputs=[
            audio_input,
            silence_duration,
            silence_level,
            keep_time
        ],
        outputs=audio_output
    )

app.launch()
