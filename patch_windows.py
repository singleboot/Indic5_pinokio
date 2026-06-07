#!/usr/bin/env python3
"""
Compatibility patches for Indic-TTS.
Makes nemo-text-processing and pyenchant optional so the server
can still run when these packages are unavailable.
Applied during install.js on all platforms as a safety net.
"""
import os

LAUNCHER_ROOT = os.path.dirname(os.path.abspath(__file__))
APP_INFERENCE = os.path.join(LAUNCHER_ROOT, "app", "inference")


def patch_text_py():
    filepath = os.path.join(APP_INFERENCE, "src", "utils", "text.py")
    if not os.path.exists(filepath):
        print(f"WARNING: {filepath} not found, skipping")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    if "HAS_NEMO" in content:
        print("text.py already patched")
        return

    content = content.replace(
        "from nemo_text_processing.text_normalization.normalize import Normalizer",
        (
            "try:\n"
            "    from nemo_text_processing.text_normalization.normalize import Normalizer\n"
            "    HAS_NEMO = True\n"
            "except ImportError:\n"
            "    HAS_NEMO = False\n"
            "    class Normalizer:\n"
            "        def normalize(self, text, verbose=False, punct_post_process=True):\n"
            "            return text"
        ),
    )

    content = content.replace(
        'self.normalizer = Normalizer(input_case="cased", lang="en")',
        'self.normalizer = Normalizer(input_case="cased", lang="en") if HAS_NEMO else Normalizer()',
    )

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print("Patched text.py - nemo_text_processing is now optional")


def patch_inference_py():
    filepath = os.path.join(APP_INFERENCE, "src", "inference.py")
    if not os.path.exists(filepath):
        print(f"WARNING: {filepath} not found, skipping")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    if "HAS_ENCHANT" in content:
        print("inference.py already patched")
        return

    # 1. Replace the enchant imports inside __init__ (within if code_mixed_found block)
    content = content.replace(
        "            import enchant\n"
        "            from enchant.tokenize import get_tokenizer",
        (
            "            try:\n"
            "                import enchant\n"
            "                from enchant.tokenize import get_tokenizer\n"
            "                HAS_ENCHANT = True\n"
            "            except Exception:\n"
            "                HAS_ENCHANT = False"
        ),
    )

    # 2. Replace enchant_dicts initialization
    content = content.replace(
        '            self.enchant_dicts = {\n'
        '                "en_US": enchant.Dict("en_US"),\n'
        '                "en_GB": enchant.Dict("en_GB"),\n'
        '            }\n'
        '            self.enchant_tokenizer = get_tokenizer("en")',
        (
            '            if HAS_ENCHANT:\n'
            '                try:\n'
            '                    self.enchant_dicts = {\n'
            '                        "en_US": enchant.Dict("en_US"),\n'
            '                        "en_GB": enchant.Dict("en_GB"),\n'
            '                    }\n'
            '                    self.enchant_tokenizer = get_tokenizer("en")\n'
            '                except Exception:\n'
            '                    HAS_ENCHANT = False\n'
            '                    self.enchant_dicts = {}\n'
            '                    self.enchant_tokenizer = None\n'
            '            else:\n'
            '                self.enchant_dicts = {}\n'
            '                self.enchant_tokenizer = None'
        ),
    )

    # 3. Guard the enchant_tokenizer usage in transliterate_native_words_using_spell_checker
    content = content.replace(
        "        tokens = [result[0] for result in self.enchant_tokenizer(input_text)]",
        "        tokens = [result[0] for result in self.enchant_tokenizer(input_text)] if self.enchant_tokenizer else input_text.split()",
    )

    # 4. Guard the enchant_dicts usage
    content = content.replace(
        '            elif self.enchant_dicts["en_US"].check(word) or self.enchant_dicts[\n'
        '                "en_GB"\n'
        '            ].check(word):',
        '            elif HAS_ENCHANT and (self.enchant_dicts["en_US"].check(word) or self.enchant_dicts[\n'
        '                "en_GB"\n'
        '            ].check(word)):',
    )

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print("Patched inference.py - pyenchant is now optional")


if __name__ == "__main__":
    patch_text_py()
    patch_inference_py()
    print("All compatibility patches applied!")
