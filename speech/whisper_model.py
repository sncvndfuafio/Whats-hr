"""
Whisper Model for speech-to-text transcription.
Loads the model once and provides a function to transcribe audio files.
Improved for Urdu: larger model, forced language, and post‑processing.
"""
import logging
import whisper
from pathlib import Path

logger = logging.getLogger(__name__)

# Global model instance (loaded once)
_model = None
# Choose model: "tiny", "base", "small", "medium", "large". "medium" is a good balance.
_model_name = "small"   # Change to "large" for best accuracy (slower, more memory)

# Mapping of common misrecognitions (phonetic) to correct Urdu words
# Extend this dictionary based on observed errors
CORRECTIONS = {
    "ولپر": "developer",
    "گرافک": "graphic",
    "تزائنر": "designer",
    "بنا": "ban",
    "کر": "kar",
    "ہیں": "hain",
    # Add more as needed
}

def _load_model():
    """Load the Whisper model if not already loaded."""
    global _model
    if _model is None:
        logger.info(f"Loading Whisper model: {_model_name}")
        try:
            _model = whisper.load_model(_model_name)
            logger.info("Whisper model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    return _model

def _normalize_text(text: str) -> str:
    """
    Apply post‑processing corrections to the transcribed text.
    Replaces common misrecognitions with the intended words.
    """
    for wrong, correct in CORRECTIONS.items():
        text = text.replace(wrong, correct)
    return text

def transcribe_audio(file_path: str, language: str = "ur") -> str:
    """
    Transcribe an audio file using Whisper.

    Args:
        file_path (str): Path to the audio file.
        language (str): Language code (default: "ur" for Urdu).

    Returns:
        str: Transcribed and corrected text, or empty string if failed.
    """
    file_path = Path(file_path)
    if not file_path.exists():
        logger.error(f"Audio file not found: {file_path}")
        return ""

    model = _load_model()
    try:
        logger.info(f"Transcribing: {file_path.name} (language: {language})")
        # Use parameters that improve accuracy
        result = model.transcribe(
            str(file_path),
            language=language,
            fp16=False,          # Ensure CPU compatibility
            temperature=0.0,     # Deterministic decoding
            best_of=5,           # Number of candidates for beam search
            beam_size=5,         # Beam search size
        )
        raw_text = result["text"].strip()
        logger.debug(f"Raw transcription: {raw_text}")
        # Post‑process
        corrected = _normalize_text(raw_text)
        logger.info(f"Transcription successful: {corrected[:100]}...")
        return corrected
    except Exception as e:
        logger.error(f"Transcription failed for {file_path}: {e}")
        return ""

# Example usage (for testing)
if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    if len(sys.argv) < 2:
        print("Usage: python whisper_model.py <audio_file>")
        sys.exit(1)

    audio_file = sys.argv[1]
    text = transcribe_audio(audio_file)
    print("Transcription:")
    print(text)