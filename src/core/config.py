"""Local display configuration; does not modify the legacy Askit settings."""
import os
from pathlib import Path
import yaml
from pydantic import BaseModel, Field

CONFIG_PATH = Path(__file__).resolve().parents[2] / 'config.local.yaml'

class RenderingConfig(BaseModel):
    target_fps: int = 60
    vsync: bool = True
    msaa_samples: int = 4
    background_color: list[float] = [0.1, 0.1, 0.15]

class WindowConfig(BaseModel):
    width: int = 1400
    height: int = 800
    maximized: bool = False

class Config(BaseModel):
    rendering: RenderingConfig = Field(default_factory=RenderingConfig)
    window: WindowConfig = Field(default_factory=WindowConfig)
    log_level: str = 'INFO'
    log_to_file: bool = False

    @classmethod
    def load(cls):
        data = yaml.safe_load(CONFIG_PATH.read_text(encoding='utf-8')) or {} if CONFIG_PATH.exists() else {}
        if os.getenv('PASKIT_LOG_LEVEL'):
            data['log_level'] = os.environ['PASKIT_LOG_LEVEL']
        return cls(**data)

    def save(self):
        CONFIG_PATH.write_text(yaml.safe_dump(self.model_dump(), sort_keys=False), encoding='utf-8')
