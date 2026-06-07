# Indic-TTS Pinokio Launcher

Text-to-Speech for 16 Indian languages powered by AI4Bharat's Indic-TTS project.

## Languages Supported

| Code | Language |
|------|----------|
| as | Assamese |
| bn | Bengali |
| brx | Bodo (female only) |
| en | English (Indian accent) |
| en+hi | Hinglish (English+Hindi code-mixed) |
| gu | Gujarati |
| hi | Hindi |
| kn | Kannada |
| ml | Malayalam |
| mni | Manipuri |
| mr | Marathi |
| or | Odia |
| pa | Punjabi |
| raj | Rajasthani |
| ta | Tamil |
| te | Telugu |

## Features

- SOTA text-to-speech models (FastPitch + HiFi-GAN V1)
- 16 Indian language support
- Lazy model loading — only the selected language is loaded into VRAM
- Gradio web interface with language/gender dropdowns
- One-click installation via Pinokio

## Installation

1. Navigate to the Indic-TTS launcher in Pinokio
2. Click "Install" to download and set up the application (~24GB of models)
3. Wait for installation to complete (requires AI bundle)

## Usage

1. Click "Start" to launch the Indic-TTS Gradio web interface
2. Select a language from the dropdown
3. Enter the text you want to convert to speech
4. Click "Generate Speech" to produce the audio
5. Use "Unload Models" to free VRAM when switching between distant languages

## Technical Details

- **Architecture**: FastPitch (spectrogram prediction) + HiFi-GAN V1 (vocoder)
- **PyTorch**: 2.1.2 with CUDA 12.1 (NVIDIA), CPU fallback (others)
- **Framework**: Coqui TTS synthesizer + AI4Bharat transliteration + asteroid denoiser
- **Server**: Gradio at `http://127.0.0.1:7860`

## Model Sources

https://github.com/AI4Bharat/Indic-TTS/releases/tag/v1-checkpoints-release

## Project Information

- **Repository**: [AI4Bharat/Indic-TTS](https://github.com/AI4Bharat/Indic-TTS)
- **Paper**: ICASSP 2023 — "Towards Building Text-To-Speech Systems for the Next Billion Users"
- **License**: MIT License

## Citation

```
@inceedings{kumar2023indictts,
  title={Indic-TTS: text-to-speech for languages of India},
  author={Kumar, Gokul Karthik and others},
  booktitle={ICASSP},
  year={2023}
}
```
