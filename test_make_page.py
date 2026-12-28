"""make-page.py: a long video cut into parts is listed part by part and plays on to the next part.

What can be abused here: a file named like a part (x-part1.mp4 in another video's folder) must not be taken as a part
of that video, and the page must not run anything from a file name (names are escaped into the page).
Run:   python -m pytest -q test_make_page.py
"""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("make_page", Path(__file__).with_name("make-page.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


def site(tmp_path, monkeypatch):
    monkeypatch.setattr(M, "HERE", tmp_path)
    monkeypatch.setattr(M, "VIDEOS", tmp_path / "videos")
    return tmp_path / "videos" / "Demos"


def make(d: Path, *names):
    d.mkdir(parents=True, exist_ok=True)
    for n in names:
        (d / n).write_bytes(b"x")


def test_parts_listed_in_order_and_chained(tmp_path, monkeypatch):
    demos = site(tmp_path, monkeypatch)
    v = demos / "20-02-product-demo-1-hour"
    make(v, *(f"20-02-product-demo-1-hour-part{i}.mp4" for i in (1, 2, 10, 3, 4, 5, 6, 7, 8, 9)), "20-02-product-demo-1-hour.srt")
    got = M.items("Demos")
    assert [g["mp4"].name for g in got] == [f"20-02-product-demo-1-hour-part{i}.mp4" for i in range(1, 11)]
    assert got[0]["title"].endswith("(part 1 of 10)") and got[0]["srt"] and got[1]["srt"] is None
    assert got[0]["next"] == got[1]["mp4"] and got[-1]["next"] is None
    page = M.page()
    assert 'data-next="videos/Demos/20-02-product-demo-1-hour/20-02-product-demo-1-hour-part2.mp4"' in page
    assert 'addEventListener("ended"' in page


def test_one_file_video_unchanged(tmp_path, monkeypatch):
    demos = site(tmp_path, monkeypatch)
    make(demos / "20-01-short", "20-01-short.mp4", "20-01-short.txt")
    got = M.items("Demos")
    assert len(got) == 1 and got[0]["mp4"].name == "20-01-short.mp4" and got[0]["txt"] and "next" not in got[0]


def test_one_part_or_other_names_are_not_parts(tmp_path, monkeypatch):
    demos = site(tmp_path, monkeypatch)
    make(demos / "a", "a-part1.mp4")                    # a single part is just the video
    make(demos / "b", "b.mp4", "other-part1.mp4", "other-part2.mp4")  # another video's parts are not b's
    got = {g["mp4"].name: g for g in M.items("Demos")}
    assert set(got) == {"a-part1.mp4", "b.mp4"} and all(not g.get("next") for g in got.values())


def test_names_escaped(tmp_path, monkeypatch):
    demos = site(tmp_path, monkeypatch)
    make(demos / 'x"<b>', 'x"<b>-part1.mp4', 'x"<b>-part2.mp4')
    page = M.page()
    assert '<b>' not in page.split("{{panels}}")[0] or "&lt;b&gt;" in page
    assert 'x"<b>' not in page


def test_the_30_minute_demo_first_in_start_here_and_the_labs_tab(tmp_path, monkeypatch):
    """Owner, 28 Dec 2026, 17:38, 17:40 and 18:35: the 30-minute demo in Start here, after The Story; "On the video site looks like everything is not
    loaded": the Labs folder had no tab, and the player was black until pressed (the first frame now shows)."""
    site(tmp_path, monkeypatch)
    make(tmp_path / "videos", "The Story.mp4")
    make(tmp_path / "videos" / "Demos" / "20-01-product-demo-30-minutes", "20-01-product-demo-30-minutes.mp4",
         "20-01-product-demo-30-minutes.srt")
    make(tmp_path / "videos" / "Labs", "lab.mp4", "lab.srt", "lab.txt")
    page = M.page()
    start = page.split('id="start-here"')[1].split("</section>")[0]
    assert start.index("▶ The Story") < start.index("the 30-minute demo</button>")
    assert 'data-tab="labs"' in page and "videos/Labs/lab.srt" in page and "videos/Labs/lab.txt" in page
    assert "https://youtu.be/N18JiQhTgUY" in page and '#t=0.5' in page and "{{" not in page


def test_no_featured_demo_when_its_file_is_missing(tmp_path, monkeypatch):
    site(tmp_path, monkeypatch)
    make(tmp_path / "videos", "The Story.mp4")
    assert M.featured() == [] and "30-minute demo</button>" not in M.page()
