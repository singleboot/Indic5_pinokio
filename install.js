module.exports = {
  requires: {
    bundle: "ai"
  },
  run: [
    {
      when: "{{!exists('app')}}",
      method: "shell.run",
      params: {
        message: [
          "git clone https://github.com/AI4Bharat/Indic-TTS.git app"
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        path: "app",
        message: [
          "echo checkpoints/ >> .gitignore",
          "echo output/ >> .gitignore"
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: [
          "uv pip install gradio",
          "uv pip install -r inference/requirements-server.txt"
        ]
      }
    },
    {
      method: "script.start",
      params: {
        uri: "torch.js",
        params: {
          venv: "env",
          path: "app"
        }
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: [
          "uv pip install numpy==1.23.5 numba==0.57.1 protobuf==3.20.3 TTS==0.22.0 ai4bharat-transliteration asteroid scipy",
          "uv pip install aksharamukha==1.9.7 num2words indic-numtowords nltk regex ffmpeg-python librosa soundfile translators pyenchant pysbd indic-nlp-library \"pydantic<2\""
        ]
      }
    },
    {
      when: "{{platform !== 'win32'}}",
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: [
          "uv pip install nemo-text-processing"
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: [
          "python ../patch_windows.py"
        ]
      }
    },
    {
      when: "{{which('brew')}}",
      method: "shell.run",
      params: {
        message: "brew install espeak-ng"
      },
      next: "models"
    },
    {
      when: "{{which('apt')}}",
      method: "shell.run",
      params: {
        sudo: true,
        message: "apt install libaio-dev espeak-ng"
      },
      next: "models"
    },
    {
      when: "{{which('yum')}}",
      method: "shell.run",
      params: {
        sudo: true,
        message: "yum install libaio-devel espeak-ng"
      },
      next: "models"
    },
    {
      when: "{{which('winget')}}",
      method: "shell.run",
      params: {
        sudo: true,
        message: "winget install --id=eSpeak-NG.eSpeak-NG -e --silent --accept-source-agreements --accept-package-agreements"
      }
    },
    {
      id: "models",
      method: "fs.download",
      params: {
        uri: [
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/as.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/bn.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/brx.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/en.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/en%2Bhi.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/gu.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/hi.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/kn.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/ml.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/mni.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/mr.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/or.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/pa.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/raj.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/ta.zip",
          "https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/te.zip"
        ],
        dir: "app/inference/checkpoints"
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        path: "app/inference/checkpoints",
        message: [
          "python -c \"import glob, os, shutil; [shutil.unpack_archive(z, '.') for z in glob.glob('*.zip')]; [os.remove(z) for z in glob.glob('*.zip')]; print('Models unpacked and zips cleaned')\""
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: [
          "python -c \"import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('averaged_perceptron_tagger'); nltk.download('averaged_perceptron_tagger_eng')\""
        ]
      }
    },
    {
      method: "notify",
      params: {
        html: "Installation complete! All 16 language models have been downloaded. Click 'Start' to launch Indic-TTS."
      }
    }
  ]
}
