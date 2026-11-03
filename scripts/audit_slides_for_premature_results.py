import re
from pathlib import Path

content = Path("scripts/generate_proposal_defense_slides_pdf.py").read_text(encoding="utf-8")
slides = re.findall(r'<div class="slide" id="slide-(\d+)">(.*?)(?=<div class="slide" id="slide-|\Z)', content, re.DOTALL)

print("="*60)
print("AUDIT: CLAIMS OF RESULTS / METRICS ON PROPOSED TOOL")
print("="*60)

for num, s_body in slides:
    title_match = re.search(r'<h1 class="slide-title">(.*?)</h1>', s_body, re.DOTALL)
    title = re.sub(r'<.*?>', '', title_match.group(1)).strip() if title_match else f"Slide {num}"
    
    matches = []
    for line in s_body.splitlines():
        cl = re.sub(r'<.*?>', ' ', line).strip()
        cl_lower = cl.lower()
        
        # Check if line talks about our system / proposed tool / objective / scope AND contains metrics or premature claims
        has_tool_ref = any(k in cl_lower for k in ["our system", "our tool", "proposed tool", "our proposed", "to test, benchmark", "quantitative metrics", "achieving"])
        has_metric = any(m in cl for m in ["%", "ms", "FPR", "achiev", "Precision", "Recall"])
        
        if has_tool_ref and has_metric:
            matches.append(cl)
            
    if matches:
        print(f"\n[FOUND IN SLIDE {num}: {title}]")
        for m in matches:
            print(f"  -> {m}")

print("\nAUDIT FINISHED.")
