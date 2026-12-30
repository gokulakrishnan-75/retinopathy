import os
import logging
from config import Config

logger = logging.getLogger(__name__)


class ModelService:
    """Loads the trained Keras model if available, or falls back gracefully to MOCK_MODE."""

    def __init__(self, model_path=None):
        self.model_path = model_path or Config.MODEL_PATH
        self.model = None
        self.loaded = False
        self.mock_mode = bool(getattr(Config, 'MOCK_MODE', True))

    def load_model(self):
        if self.mock_mode:
            logger.info('Running in MOCK_MODE — skipping Keras model load.')
            self.loaded = False
            return False

        if not os.path.exists(self.model_path):
            logger.warning(f'Model file not found at {self.model_path}. Falling back to MOCK_MODE.')
            self.mock_mode = True
            self.loaded = False
            return False

        try:
            import keras
            self.model = keras.models.load_model(self.model_path)
            self.loaded = True
            logger.info(f'Loaded Keras model from {self.model_path}')
            return True
        except Exception as exc:
            logger.error(f'Failed to load model {self.model_path}: {exc}')
            self.mock_mode = True
            self.loaded = False
            return False

    def get_model_info(self):
        return {
            'name': os.path.basename(self.model_path) if self.loaded else 'model.keras · Mock Mode',
            'path': self.model_path,
            'input_size': f'{Config.IMAGE_WIDTH}x{Config.IMAGE_HEIGHT}',
            'classes': Config.CLASS_NAMES,
            'mock_mode': self.mock_mode,
            'loaded': self.loaded
        }
