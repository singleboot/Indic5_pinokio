#!/usr/bin/env python3
import os
import sys
import io
import tempfile
from pathlib import Path

import torch
import gradio as gr
import numpy as np
from scipy.io.wavfile import write as scipy_wav_write

CHECKPOINTS_DIR = Path("checkpoints")
SUPPORTED_LANGUAGES = {
    "as": "Assamese",
    "bn": "Bengali",
    "brx": "Bodo",
    "en": "English (Indian accent)",
    "en+hi": "Hinglish (English+Hindi)",
    "gu": "Gujarati",
    "hi": "Hindi",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mni": "Manipuri",
    "mr": "Marathi",
    "or": "Odia",
    "pa": "Punjabi",
    "raj": "Rajasthani",
    "ta": "Tamil",
    "te": "Telugu",
}

GENDER_OPTIONS = {
    "brx": ["female"],
}
DEFAULT_GENDER = ["female", "male"]

use_cuda = torch.cuda.is_available()
print(f"CUDA available: {use_cuda}")
if use_cuda:
    print(f"GPU: {torch.cuda.get_device_name(0)}")

models_cache = {}
engine = None


def get_available_languages():
    available = []
    for lang_code in sorted(SUPPORTED_LANGUAGES.keys()):
        ckpt_dir = CHECKPOINTS_DIR / lang_code
        if ckpt_dir.is_dir():
            fastpitch = ckpt_dir / "fastpitch" / "best_model.pth"
            hifigan = ckpt_dir / "hifigan" / "best_model.pth"
            if fastpitch.exists() and hifigan.exists():
                available.append((lang_code, SUPPORTED_LANGUAGES[lang_code]))
    if not available:
        print(f"WARNING: No checkpoint directories found in {CHECKPOINTS_DIR.resolve()}")
    return available


def load_model(lang):
    if lang in models_cache:
        return models_cache[lang]
    from TTS.utils.synthesizer import Synthesizer
    ckpt_dir = str(CHECKPOINTS_DIR / lang)
    print(f"Loading model for {SUPPORTED_LANGUAGES.get(lang, lang)} ({lang})...")
    synth = Synthesizer(
        tts_checkpoint=f"{ckpt_dir}/fastpitch/best_model.pth",
        tts_config_path=f"{ckpt_dir}/fastpitch/config.json",
        tts_speakers_file=f"{ckpt_dir}/fastpitch/speakers.pth",
        tts_languages_file=None,
        vocoder_checkpoint=f"{ckpt_dir}/hifigan/best_model.pth",
        vocoder_config=f"{ckpt_dir}/hifigan/config.json",
        encoder_checkpoint="",
        encoder_config="",
        use_cuda=use_cuda,
    )
    models_cache[lang] = synth
    print(f"Model loaded for {lang}")
    return synth


def get_engine():
    global engine
    if engine is not None:
        return engine
    from src.inference import TextToSpeechEngine
    print("Initializing TTS Engine...")
    engine = TextToSpeechEngine(
        models=models_cache,
        allow_transliteration=True,
        enable_denoiser=True,
    )
    return engine


def unload_all_models():
    global engine
    models_cache.clear()
    engine = None
    if use_cuda:
        torch.cuda.empty_cache()
    return "All models unloaded. VRAM freed."


def generate_speech(text, lang_code, gender):
    if not text or not text.strip():
        return None, "Please enter some text."
    if lang_code not in SUPPORTED_LANGUAGES:
        return None, f"Unsupported language: {lang_code}"
    if lang_code == "brx" and gender == "male":
        return None, "Bodo only supports female speaker."
    try:
        load_model(lang_code)
        tts_engine = get_engine()
        tts_engine.models = models_cache
        print(f"Generating speech: lang={lang_code}, gender={gender}, text_len={len(text)}")
        from src.models.request import TTSRequest, Sentence, TTSConfig
        from src.models.common import Language
        request = TTSRequest(
            input=[Sentence(source=text)],
            config=TTSConfig(
                language=Language(sourceLanguage=lang_code),
                gender=gender,
            ),
        )
        response = tts_engine.infer_from_request(request)
        if not response.audio:
            return None, "No audio generated."
        audio_content = response.audio[0].audioContent
        import base64
        wav_bytes = base64.b64decode(audio_content)
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.write(wav_bytes)
        tmp.close()
        lang_name = SUPPORTED_LANGUAGES.get(lang_code, lang_code)
        return tmp.name, f"Generated {lang_name} speech ({gender})"
    except Exception as e:
        import traceback
        traceback.print_exc()
        return None, f"Error: {str(e)}"


available_langs = get_available_languages()
lang_choices = [(f"{code} - {name}", code) for code, name in available_langs]
default_lang = available_langs[0][0] if available_langs else "hi"
default_gender = GENDER_OPTIONS.get(default_lang, DEFAULT_GENDER)[0]


def update_gender_choices(lang_code):
    genders = GENDER_OPTIONS.get(lang_code, DEFAULT_GENDER)
    return gr.Dropdown(choices=genders, value=genders[0])


with gr.Blocks(title="Indic-TTS", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# Indic-TTS\nText-to-Speech for Indian Languages")
    if not available_langs:
        gr.Markdown("**No models found!** Please run the install script to download model checkpoints.")
    else:
        gr.Markdown(f"**{len(available_langs)} languages available** | GPU: {'Yes (' + torch.cuda.get_device_name(0) + ')' if use_cuda else 'No (CPU mode)'}")

    with gr.Row():
        with gr.Column(scale=1):
            text_input = gr.Textbox(
                label="Input Text",
                placeholder="Enter text in the selected language...",
                lines=5,
            )
            lang_dropdown = gr.Dropdown(
                choices=lang_choices,
                value=default_lang,
                label="Language",
            )
            gender_dropdown = gr.Dropdown(
                choices=GENDER_OPTIONS.get(default_lang, DEFAULT_GENDER),
                value=default_gender,
                label="Speaker Gender",
            )
            with gr.Row():
                generate_btn = gr.Button("Generate Speech", variant="primary")
                unload_btn = gr.Button("Unload Models", variant="secondary")

        with gr.Column(scale=1):
            audio_output = gr.Audio(label="Generated Audio", type="filepath")
            status_output = gr.Textbox(label="Status", interactive=False, max_lines=3)

    lang_dropdown.change(
        fn=update_gender_choices,
        inputs=[lang_dropdown],
        outputs=[gender_dropdown],
    )
    generate_btn.click(
        fn=generate_speech,
        inputs=[text_input, lang_dropdown, gender_dropdown],
        outputs=[audio_output, status_output],
    )
    unload_btn.click(
        fn=unload_all_models,
        inputs=[],
        outputs=[status_output],
    )

    demo.launch(
        server_name="127.0.0.1",
        server_port=int(os.environ.get("INDIC_TTS_PORT", "7860")),
        share=False,
        inbrowser=True,
    )
