# ============================================
# features.py (Final Tuned Version)
# ============================================

import re
import numpy as np

KEYWORDS = re.compile(
    r"\b("
    r"if|elif|else|for|while|switch|case|catch|throw|try|class|def|"
    r"function|return|break|continue|public|private|static|void|new|"
    r"import|package|int|float|double|boolean|var|let|const"
    r")\b"
)

def extract_features_from_text(text: str) -> dict:
    """Extract language-agnostic complexity metrics from code."""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    loc = len(lines)
    avg_line_len = np.mean([len(ln) for ln in lines]) if lines else 0
    keywords = len(KEYWORDS.findall(text))
    braces = text.count("{") + text.count("}") + text.count("(") + text.count(")")
    indent_depth = np.mean([(len(ln) - len(ln.lstrip(' '))) / 4 for ln in lines]) if lines else 0
    control_structs = len(re.findall(r'\b(if|for|while|try|switch)\b', text))
    nesting_hint = indent_depth + 0.5 * control_structs

    # Keep ranges realistic
    loc = min(loc, 300)
    avg_line_len = min(avg_line_len, 100)
    keywords = min(keywords, 50)
    braces = min(braces, 40)
    nesting_hint = min(nesting_hint, 30)

    return {
        "loc": loc,
        "avg_line_len": avg_line_len,
        "keywords": keywords,
        "braces": braces,
        "nesting_hint": nesting_hint
    }


if __name__ == "__main__":
    sample = """\
def example(x):
    if x > 0:
        for i in range(x):
            if i % 2 == 0:
                print(i)
    else:
        return 0
"""
    print(extract_features_from_text(sample))
