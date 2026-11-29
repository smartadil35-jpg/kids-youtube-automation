import unittest

from story_agents import StoryPipeline


class StoryPipelineTests(unittest.TestCase):
    def test_pipeline_returns_four_scene_story(self):
        result = StoryPipeline().run(seed=7)
        self.assertTrue(result.safety["passed"])
        self.assertTrue(result.quality["passed"])
        self.assertEqual(len(result.scenes), 4)
        self.assertTrue(result.title)
        self.assertTrue(result.narration)

    def test_seed_is_reproducible(self):
        first = StoryPipeline().run(seed=11)
        second = StoryPipeline().run(seed=11)
        self.assertEqual(first.title, second.title)
        self.assertEqual(first.narration, second.narration)


if __name__ == "__main__":
    unittest.main()
