#!/usr/bin/env python3
"""Build a daily-updated Shadowrocket configuration from Johnshall's source."""

from __future__ import annotations

import re
import sys
from pathlib import Path


MARKER = "# BEGIN local routing patch"
GROUPS = """# BEGIN local routing patch
[Proxy Group]
# Import this exact local node and set its Proxy Through to the airport HK04 node.
RackNerd-Exit = select,policy-regex-filter=^RackNerd-SanJose$
AI-JP-SG-Auto = url-test,policy-regex-filter=🇯🇵|JP|Japan|日本|东京|Tokyo|大阪|Osaka|🇸🇬|SG|Singapore|新加坡,url=http://www.gstatic.com/generate_204,interval=600,tolerance=50,timeout=5
Oracle-AI-Auto = fallback,policy-regex-filter=Oracle|oracle|San Jose|SanJose|圣何塞,AI-JP-SG-Auto,url=https://www.gstatic.com/generate_204,interval=300,timeout=8
OpenAI-JP-SG-Auto = url-test,policy-regex-filter=🇯🇵|JP|Japan|日本|东京|Tokyo|大阪|Osaka|🇸🇬|SG|Singapore|新加坡,url=https://chatgpt.com,interval=600,tolerance=50,timeout=5
Gemini-JP-SG-Auto = url-test,policy-regex-filter=🇯🇵|JP|Japan|日本|东京|Tokyo|大阪|Osaka|🇸🇬|SG|Singapore|新加坡,url=https://gemini.google.com,interval=600,tolerance=50,timeout=5
HK-Auto = url-test,policy-regex-filter=🇭🇰|HK|Hong Kong|HongKong|香港,url=http://www.gstatic.com/generate_204,interval=600,tolerance=50,timeout=5
# END local routing patch

"""
RULES = """# BEGIN local routing patch
# Fixed RackNerd exit; the local node carries the HK04 Proxy Through setting.
# YouTube rules precede the broader Google rules.
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/YouTube/YouTube.list,RackNerd-Exit
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/OpenAI/OpenAI.list,RackNerd-Exit
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/Claude/Claude.list,RackNerd-Exit
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/Gemini/Gemini.list,RackNerd-Exit
RULE-SET,https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/Google/Google.list,RackNerd-Exit
DOMAIN-SUFFIX,youtube.com,RackNerd-Exit
DOMAIN-SUFFIX,youtu.be,RackNerd-Exit
DOMAIN-SUFFIX,googlevideo.com,RackNerd-Exit
DOMAIN-SUFFIX,ytimg.com,RackNerd-Exit
DOMAIN-SUFFIX,youtube-nocookie.com,RackNerd-Exit
DOMAIN-SUFFIX,ggpht.com,RackNerd-Exit
DOMAIN-SUFFIX,google.com,RackNerd-Exit
DOMAIN-SUFFIX,google.com.hk,RackNerd-Exit
DOMAIN-SUFFIX,googleapis.com,RackNerd-Exit
DOMAIN-SUFFIX,gstatic.com,RackNerd-Exit
DOMAIN-SUFFIX,googleusercontent.com,RackNerd-Exit
DOMAIN-SUFFIX,google.ai,RackNerd-Exit
DOMAIN-SUFFIX,chatgpt.com,RackNerd-Exit
DOMAIN-SUFFIX,openai.com,RackNerd-Exit
DOMAIN-SUFFIX,oaistatic.com,RackNerd-Exit
DOMAIN-SUFFIX,oaiusercontent.com,RackNerd-Exit
DOMAIN-SUFFIX,claude.ai,RackNerd-Exit
DOMAIN-SUFFIX,anthropic.com,RackNerd-Exit
DOMAIN-SUFFIX,muse.ai,RackNerd-Exit
DOMAIN-SUFFIX,api.meta.ai,RackNerd-Exit
DOMAIN-SUFFIX,antigravity.google,RackNerd-Exit
DOMAIN-SUFFIX,antigravity-cli-auto-updater-974169037036.us-central1.run.app,RackNerd-Exit
# END local routing patch

"""


def transform(source: str) -> str:
    """Return the upstream configuration with the local routing policy applied."""
    if MARKER in source:
        raise ValueError("source already contains the local routing patch")
    if "[Rule]" not in source:
        raise ValueError("upstream configuration has no [Rule] section")

    source = source.replace("[Rule]\n", f"{GROUPS}[Rule]\n", 1)
    rule_start = source.index("[Rule]\n") + len("[Rule]\n")
    next_section = re.search(r"^\[[^\]]+\]\s*$", source[rule_start:], re.MULTILINE)
    rule_end = rule_start + next_section.start() if next_section else len(source)

    before = source[:rule_start]
    rule_section = source[rule_start:rule_end]
    after = source[rule_end:]
    rule_section = re.sub(r",(?:Proxy|PROXY)(?=,|\s*$)", ",HK-Auto", rule_section, flags=re.MULTILINE)
    return before + RULES + rule_section + after


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: build_shadowrocket_config.py INPUT.conf OUTPUT.conf", file=sys.stderr)
        return 2

    source_path, output_path = (Path(value) for value in sys.argv[1:])
    try:
        output = transform(source_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
