import contextlib
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import l10n


class CoverageTests(unittest.TestCase):
    def test_player_names_keep_the_world_item_with_the_same_spelling(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            engine = root / "engine"
            worlds = root / "worlds"
            (engine / "rulesets").mkdir(parents=True)
            l10n.write_text_file(engine / "ui/menu/settings_catalog.yml", "{}")
            l10n.write_text_file(engine / "data_tables/english/pc_names.txt",
                                 "Header\n Maul \t*end\t\t\t\t\t\tJade\tIgnored\n")
            l10n.write_text_file(worlds / "mm9/data_tables/items.txt", "Name\nMaul\n")
            with patch.multiple(l10n, ROOT=root, ENGINE=engine, WORLDS=worlds):
                domains = l10n.build_template().domains
            self.assertEqual(set(domains["engine"]), {("player name", "Maul"), ("player name", "Jade")})
            self.assertIn(("", "Maul"), domains["mm9"])

    def test_a_world_item_keeps_its_name_beside_an_engine_text_that_is_no_item(self):
        source = l10n.Template()
        source.add("engine", "Whisper", "assets_dev/engine/data_tables/npc.txt:103")
        source.add("engine", "Dagger", "assets_dev/engine/data_tables/items.txt:20")
        source.add("engine", "Exit", "game/ui/Menu.cpp:1")
        source.add("xeen", "Whisper", "assets_dev/worlds/xeen/data_tables/items.txt:234")
        source.add("xeen", "Dagger", "assets_dev/worlds/xeen/data_tables/items.txt:12")
        source.add("xeen", "Exit", "assets_dev/worlds/xeen/events/maps/a.lua:1")
        extractors = [name for name in dir(l10n) if name.startswith("extract_")]
        with patch.multiple(l10n, Template=lambda: source, **{name: lambda template: None for name in extractors}):
            self.assertEqual(set(l10n.build_template().domains["xeen"]), {("", "Whisper")})

    def test_release_checks_live_text_and_context(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as log:
            root = Path(folder)
            source = l10n.Template()
            source.add("engine", "Light", "spells.txt:1")
            with patch.object(l10n, "LANGUAGES", root), patch.object(l10n, "TEMPLATES", root / "templates"), \
                    patch.object(l10n, "build_template", return_value=source):
                l10n.cmd_extract(None)
                text = root / "cs" / "text"
                text.mkdir(parents=True)
                spell = l10n.Entry("Light")
                spell.msgstr = ["Světlo"]
                l10n.write_po(text / "engine.po", l10n.template_header(), [spell])
                args = SimpleNamespace(languages=["cs"], strict=True, list=True)
                source.add("engine", "Light", "density.cpp:2", context="doomfall")
                self.assertEqual(l10n.cmd_report(args), 1)
                self.assertIn("Stale translation templates", log.getvalue())
                self.assertIn("[missing] density.cpp:2", log.getvalue())

                l10n.cmd_extract(None)
                l10n.cmd_update(args)
                self.assertEqual(l10n.cmd_report(args), 1)
                density = l10n.Entry("Light", context="doomfall")
                density.msgstr = ["Mírně zvýšená"]
                l10n.write_po(text / "engine.po", l10n.template_header(), [spell, density])
                source.domains["engine"][density.key].references = ["density.cpp:3"]
                self.assertEqual(l10n.cmd_report(args), 0)

    def test_draft_fills_only_the_requested_domain(self):
        entry = l10n.Entry("Coven Witch")
        entry.msgstr = ["Zirkelhexe"]
        with tempfile.TemporaryDirectory() as folder, patch.object(l10n, "LANGUAGES", Path(folder)), \
                patch.object(l10n, "load_templates", return_value={"engine": [entry], "xeen": [entry]}):
            text = Path(folder) / "de" / "text"
            text.mkdir(parents=True)
            l10n.write_po(text / "xeen.po", l10n.template_header(), [entry])
            self.assertNotIn(("engine", entry.key), l10n._translated_keys(l10n.load_language("de")))
            draft = Path(folder) / "draft.json"
            draft.write_text(json.dumps([dict(domain="engine", msgid=entry.msgid, msgstr="Hexe des Zirkels")]))
            l10n.import_machine(SimpleNamespace(lang="de", file=draft, label="test"))
            files = l10n.load_language("de")
            self.assertEqual(files["engine"][1][0].msgstr, ["Hexe des Zirkels"])
            self.assertEqual(files["xeen"][1][0].msgstr, ["Zirkelhexe"])

    def test_only_the_leader_pronouns_may_be_dropped_or_repeated(self):
        english = "%31 told %32 companions what %33 saw on %30."
        self.assertFalse(l10n.mismatch(english, "%31 na %30."))
        self.assertFalse(l10n.mismatch(english, "%33 %31 %32 %32 %30"))
        self.assertTrue(l10n.mismatch(english, "%31 %32 %33 %34 %30"))
        self.assertTrue(l10n.mismatch(english, "%32 %33 %30"))
        self.assertTrue(l10n.mismatch("It passes to %35.", "Es geht."))


if __name__ == "__main__":
    unittest.main()
