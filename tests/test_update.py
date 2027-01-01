import json, re, sys, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import update as u  # noqa: E402


def source(n=8, **change):
    return {"providers": [{"name": f"S{i}", "category": "provider_api", "flag": "", "url": "https://a.b/k", "baseUrl": "https://a.b/v1", "description": "d",
                           "models": [{"id": "m|<b>", "name": "m", "context": "1K", "maxOutput": "1K", "modality": "Text + Vision (reasoning)", "rateLimit": "<=5 RPD (shared)"}]} | change for i in range(n)]}


class Update(unittest.TestCase):
    def test_foreign_text_cannot_break_the_table(self):
        p = u.check(source())[0]
        self.assertEqual(p["models"][0]["id"], "mb")
        row = u.table(p).splitlines()[-1]
        self.assertEqual(row, "| `mb` | 1K | 1K | текст, картинки, рассуждает | до 5 RPD (на все модели) |")

    def test_bad_source_is_refused_and_keeps_data(self):
        for bad in (source(3), source(url="javascript:alert(1)")):
            with self.assertRaises(ValueError):
                u.check(bad)
        before = (ROOT / "data" / "providers.json").read_bytes()
        with mock.patch("urllib.request.urlopen", side_effect=OSError("no")):
            u.refresh()
        self.assertEqual((ROOT / "data" / "providers.json").read_bytes(), before)

    def test_service_without_or_with_old_translation(self):
        p = u.check(source())[0]
        self.assertIn("описание готовим", u.service(p, {}, {}))
        self.assertIn("недавно изменились", u.service(p, {"S0": {"hash": "x", "need": "Почта", "text": "Т."}}, {}))

    def test_readme_is_current_and_links_work(self):
        t = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(u.build(t), t)
        names = {u.anchor(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", h)) for h in re.findall(r"^#{1,4} (.+)$", t, re.M)}
        for a in re.findall(r"\(#([^)]+)\)", t):
            self.assertIn(a, names)
        for f in [ROOT / "README.md", ROOT / "CONTRIBUTING.md", *ROOT.glob("docs/*.md")]:
            s = f.read_text(encoding="utf-8")
            if "/go/" in s:   # the page that carries the link must say that it is a partner link
                self.assertRegex(s, r"(?i)ссылка на VPN партнёрская", f.name)
            for m in re.finditer(r"\]\((?!https?://|#|mailto:)([^)#]+)", s):
                self.assertTrue((f.parent / m[1]).exists(), f"{f.name}: {m[1]}")


if __name__ == "__main__":
    unittest.main()
