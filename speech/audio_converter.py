"""
Audio conversion utilities for voice notes.
Converts .ogg (Opus) files to .wav using pydub.
"""
import logging
from pathlib import Path
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

logger = logging.getLogger(__name__)


class AudioConverter:
    """
    Handles conversion of audio files, primarily .ogg to .wav.
    """

    @staticmethod
    def convert_ogg_to_wav(input_path: Path) -> Path:
        """
        Convert an .ogg audio file to .wav format.

        Args:
            input_path (Path): Path to the input .ogg file.

        Returns:
            Path: Path to the converted .wav file.

        Raises:
            FileNotFoundError: If input file does not exist.
            CouldntDecodeError: If audio cannot be decoded.
            Exception: For other conversion errors.
        """
        input_path = Path(input_path)
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        # Ensure input is .ogg
        if input_path.suffix.lower() != '.ogg':
            raise ValueError(f"Input file must be .ogg, got {input_path.suffix}")

        # Output path: same directory, .wav extension
        output_path = input_path.with_suffix('.wav')

        try:
            logger.info(f"Converting {input_path.name} to .wav...")
            audio = AudioSegment.from_ogg(input_path)
            audio.export(output_path, format="wav")
            logger.info(f"Conversion successful: {output_path}")
            return output_path
        except CouldntDecodeError as e:
            logger.error(f"Failed to decode audio: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during conversion: {e}")
            raise