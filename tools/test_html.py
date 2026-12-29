"""Run pointer and keyboard interactions in an isolated headless Chrome profile."""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
chrome = (os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
          or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

# Place the checks after the generated page script. Only successful interaction
# sets the marker on the document, so a JS exception also fails the test.
checks = """
<script>
const svg = document.querySelector("svg"), hint = document.getElementById("hint");
const key = key => svg.dispatchEvent(new KeyboardEvent("keydown", {key, bubbles:true}));
let step = 0;
function expect(ok) {
  document.body.dataset.checked = String(++step);
  if (!ok) throw Error("Tooltip assertion failed");
}
svg.focus();
expect(document.activeElement === svg && hint.hidden);
key("ArrowRight");
expect(!hint.hidden && hint.textContent.includes("Apple"));
key("ArrowRight");
expect(hint.textContent.includes("Pear"));
key("ArrowLeft");
expect(hint.textContent.includes("Apple"));
key("Escape");
expect(hint.hidden);
const h = JSON.parse(document.getElementById("hints").textContent)[1];
const p = new DOMPoint(h.x + h.w / 2, h.y + h.h / 2).matrixTransform(svg.getScreenCTM());
svg.dispatchEvent(new PointerEvent("pointermove", {clientX:p.x, clientY:p.y}));
expect(!hint.hidden && hint.textContent.includes("Pear"));
svg.dispatchEvent(new PointerEvent("pointerleave", {pointerType:"mouse"}));
expect(hint.hidden);
key("ArrowLeft");
expect(hint.textContent.includes("Pear"));
svg.dispatchEvent(new FocusEvent("blur"));
expect(hint.hidden);
document.body.dataset.checked = "passed";
</script>
"""
with tempfile.TemporaryDirectory() as folder:
    data = Path(folder, "fruit.csv")
    data.write_text("fruit,count\nApple,3\nPear,5\n")
    page = Path(folder, "chart.html")
    subprocess.run([root / "target/bplot", "draw", data, "--geom", "bar", "--x", "fruit",
                    "--y", "count", "-o", page], check=True, stdout=subprocess.PIPE)
    page.write_text(page.read_text().replace("</body>", checks + "</body>"))
    result = subprocess.run([chrome, "--headless", "--disable-background-networking",
                             f"--user-data-dir={folder}/profile", "--dump-dom", page.as_uri()],
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0 and 'data-checked="passed"' in result.stdout, (result.returncode, result.stdout.partition("<body")[2][:100], result.stderr[-350:])
    print("HTML pointer, focus, arrow keys and Escape passed")
