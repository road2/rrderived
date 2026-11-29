import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("builder", ROOT / "scripts/build_shadowrocket_config.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class RackNerdRoutingTests(unittest.TestCase):
    def test_exact_node_filter_excludes_other_exits(self):
        for text, group in [(builder.GROUPS, "RackNerd-Exit"),
                            ((ROOT / "modules/personal.module").read_text(encoding="utf-8"), "Personal-RackNerd")]:
            line = next(x for x in text.splitlines() if x.startswith(group + " ="))
            self.assertEqual(line.split("=", 1)[1].strip(),
                             "select,policy-regex-filter=^RackNerd-SanJose$")
            pattern = line.split("policy-regex-filter=", 1)[1]
            self.assertTrue(re.fullmatch(pattern, "RackNerd-SanJose"))
            for other in ["Oracle-Reality", "HK04", "RackNerd-Other", "Other-RackNerd-SanJose"]:
                self.assertIsNone(re.fullmatch(pattern, other))

    def test_services_precede_upstream_rules_and_other_policies_survive(self):
        result = builder.transform("[General]\ndns-server = system\n[Rule]\n"
                                   "DOMAIN-SUFFIX,x.com,Proxy\nDOMAIN-SUFFIX,qq.com,DIRECT\nFINAL,PROXY\n")
        for service in ["YouTube", "Google", "OpenAI", "Claude", "Gemini"]:
            self.assertIn(f"/{service}/{service}.list,RackNerd-Exit", result)
        self.assertLess(result.index("/YouTube/YouTube.list"), result.index("/Google/Google.list"))
        self.assertLess(result.index("/Google/Google.list"), result.index("DOMAIN-SUFFIX,x.com,HK-Auto"))
        self.assertIn("DOMAIN-SUFFIX,qq.com,DIRECT", result)
        self.assertIn("FINAL,HK-Auto", result)
        self.assertIn("dns-server = system", result)

    def test_published_artifact_matches_current_builder(self):
        text = (ROOT / "published/shadowrocket-custom.conf").read_text(encoding="utf-8")
        base = re.sub(r"# BEGIN local routing patch\n.*?# END local routing patch\n\n",
                      "", text, flags=re.DOTALL)
        self.assertEqual(builder.transform(base), text)

    def test_module_services_share_one_fixed_exit(self):
        text = (ROOT / "modules/personal.module").read_text(encoding="utf-8")
        self.assertIn("Personal-AI = select,Personal-RackNerd", text)
        self.assertIn("Personal-Muse = select,Personal-RackNerd", text)
        for service in ["YouTube", "Google"]:
            self.assertIn(f"/{service}/{service}.list,Personal-RackNerd", text)
        self.assertIn("DOMAIN-SUFFIX,antigravity.google,Personal-AI", text)
        self.assertIn("DOMAIN-SUFFIX,microsoftonline.com,Personal-Microsoft", text)

    def test_public_files_have_no_endpoint_credentials(self):
        for path in [ROOT / "modules/personal.module", ROOT / "published/shadowrocket-custom.conf"]:
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?i)vless://|192\.210\.248\.85|privatekey\s*[:=]")


if __name__ == "__main__":
    unittest.main()
