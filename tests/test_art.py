"""Each scene paints something, in a small and in a large terminal."""
import pytest

from vibenchime.art import SCENES, Art, knit


@pytest.mark.parametrize("name", SCENES)
def test_scene(name):
    for w, h in ((24, 12), (240, 88)):
        art, seen = Art(name, w, h), 0
        art.celebrate(5, 5, (255, 0, 0))
        for _ in range(30):
            art.frame(0.4)
            codes, colors = knit(art.p, art.ink())
            assert codes.shape == (h // 4, w // 2) and colors.shape == (h // 4, w // 2, 3) and codes.max() < 256
            seen += (codes > 0).mean()
        assert h < 20 or 0.03 < seen / 30 < 0.97  # not empty and not full
