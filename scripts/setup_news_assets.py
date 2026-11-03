import os
import shutil
from pathlib import Path

src_dir = Path(r"C:\Users\akem2\.gemini\antigravity-ide\brain\11cf260a-b53c-4939-be89-053cbe93dd17\.user_uploaded")
dest_dir = Path(r"c:\Users\akem2\Projects\Quantum-Safe-Secure-Code-Reviewer\fyp\02_Presentation_and_Pitch\news_assets")
dest_dir.mkdir(parents=True, exist_ok=True)

mapping = {
    "media_1792906437558.png": "news_1_the_star_header.png",
    "media_1792906604381.png": "news_2_the_star_body.png",
    "media_1792906741926.png": "news_3_nist_standards.png",
    "media_1792906983071.png": "news_4_cisa_call_to_action.png"
}

for src_name, dest_name in mapping.items():
    src_path = src_dir / src_name
    dest_path = dest_dir / dest_name
    shutil.copy2(src_path, dest_path)
    print(f"Copied {src_name} -> {dest_path} ({dest_path.stat().st_size} bytes)")
