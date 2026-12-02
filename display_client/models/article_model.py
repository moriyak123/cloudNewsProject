from dataclasses import dataclass, field
from typing import List


@dataclass
class Entity:
    name: str
    type: str
    image_url: str = ""


@dataclass
class Article:
    globalid: str
    title: str
    body: str
    topic: str
    labels: List[str] = field(default_factory=list)
    remarks: str = ""
    entities: List[Entity] = field(default_factory=list)
