"""First version of the multi-agent story pipeline.

These agents are deterministic and run without paid API access.
They establish the pipeline contract; an LLM-backed provider can be added later.
"""
from __future__ import annotations

import random
import re
from dataclasses import asdict, dataclass
from typing import Dict, List


@dataclass
class StoryBrief:
    topic: str
    hero: str
    setting: str
    lesson: str


@dataclass
class StoryPackage:
    title: str
    brief: Dict[str, str]
    narration: str
    scenes: List[Dict[str, str]]
    safety: Dict[str, object]
    quality: Dict[str, object]


class ManagerAgent:
    """Chooses a child-friendly brief for the writer."""

    TOPICS = [
        ("friendship", "Teddy Bear", "Rainbow Forest", "helping friends"),
        ("sharing", "Baby Elephant", "Sunny Playground", "sharing with others"),
        ("kindness", "Little Lion", "Flower Garden", "being kind"),
        ("teamwork", "Cute Bunny", "Candy Village", "working together"),
        ("honesty", "Baby Panda", "Little Farm", "telling the truth"),
    ]

    def create_brief(self, seed: int | None = None) -> StoryBrief:
        topic, hero, setting, lesson = random.Random(seed).choice(self.TOPICS)
        return StoryBrief(topic, hero, setting, lesson)


class WriterAgent:
    """Turns a brief into short narration and a simple scene outline."""

    def write(self, brief: StoryBrief) -> tuple[str, List[Dict[str, str]], str]:
        title = f"{brief.hero} and the {brief.setting} Adventure"
        narration = (
            f"Hello, little friends! Today, {brief.hero} visits the {brief.setting}. "
            f"There, a little friend needs help. {brief.hero} stops and listens. "
            f"Together, they find a kind and clever solution. Everyone feels happy. "
            f"Our {brief.hero} learns about {brief.lesson}. "
            "Remember, small kind actions can make a big difference. Bye, friends!"
        )
        scenes = [
            {"name": "Welcome", "visual": f"{brief.hero} arrives at the {brief.setting}.", "action": "The hero waves to the audience."},
            {"name": "The Problem", "visual": "A little friend needs help.", "action": "The hero notices and listens."},
            {"name": "Teamwork", "visual": "Friends work together.", "action": "They solve the simple problem safely."},
            {"name": "Happy Ending", "visual": "The friends celebrate together.", "action": f"The hero shares the lesson: {brief.lesson}."},
        ]
        return title, scenes, narration


class KidsSafetyAgent:
    """Rejects common unsafe or unsuitable story elements."""

    BLOCKED = (
        "weapon", "gun", "knife", "blood", "gore", "suicide",
        "self-harm", "adult content", "drug", "tobacco",
    )

    def review(self, text: str) -> Dict[str, object]:
        lowered = text.lower()
        matches = [term for term in self.BLOCKED if re.search(r"\b" + re.escape(term) + r"\b", lowered)]
        return {"passed": not matches, "flags": matches}


class QualityAgent:
    """Checks basic length, structure, and scene coverage."""

    def review(self, title: str, narration: str, scenes: List[Dict[str, str]]) -> Dict[str, object]:
        words = len(re.findall(r"\b[\w']+\b", narration))
        checks = {
            "title_present": bool(title.strip()),
            "narration_length_ok": 35 <= words <= 110,
            "four_scenes": len(scenes) == 4,
            "scene_fields_complete": all(
                all(scene.get(key, "").strip() for key in ("name", "visual", "action"))
                for scene in scenes
            ),
        }
        return {"passed": all(checks.values()), "word_count": words, "checks": checks}


class StoryPipeline:
    def __init__(self) -> None:
        self.manager = ManagerAgent()
        self.writer = WriterAgent()
        self.safety = KidsSafetyAgent()
        self.quality = QualityAgent()

    def run(self, seed: int | None = None) -> StoryPackage:
        brief = self.manager.create_brief(seed)
        title, scenes, narration = self.writer.write(brief)
        safety = self.safety.review(title + " " + narration)
        quality = self.quality.review(title, narration, scenes)
        if not safety["passed"]:
            raise ValueError(f"Kids safety review failed: {safety['flags']}")
        if not quality["passed"]:
            raise ValueError(f"Story quality review failed: {quality['checks']}")
        return StoryPackage(
            title=title,
            brief=asdict(brief),
            narration=narration,
            scenes=scenes,
            safety=safety,
            quality=quality,
        )


if __name__ == "__main__":
    import json
    print(json.dumps(asdict(StoryPipeline().run()), indent=2))
