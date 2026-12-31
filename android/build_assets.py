"""Sync desktop web_ui.py and offline Vazirmatn.woff2 into Android assets."""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import web_ui

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "src", "main", "assets")
os.makedirs(ASSETS, exist_ok=True)

BRIDGE_JS = r"""
window.__androidPending = {};
window.__androidSeq = 0;
window.__onAndroidResp = function(id, status, jsonText){
  const cb = window.__androidPending[id];
  if(!cb) return;
  delete window.__androidPending[id];
  try{
    const data = JSON.parse(jsonText);
    if(status >= 400 || data.error) cb.reject(new Error(data.error || ('HTTP '+status)));
    else cb.resolve(data);
  }catch(e){ cb.reject(e); }
};
const __origApi = api;
api = function(path, body=null){
  if(window.AndroidBridge && typeof window.AndroidBridge.call === 'function'){
    return new Promise((resolve, reject)=>{
      const id = 'r' + (++window.__androidSeq);
      window.__androidPending[id] = {resolve, reject};
      window.AndroidBridge.call(id, body ? 'POST' : 'GET', path, body ? JSON.stringify(body) : '');
    });
  }
  return __origApi(path, body);
};
"""

html = web_ui.HTML_PAGE
# Use relative font URL for file:///android_asset/
html = html.replace('url("/fonts/Vazirmatn.woff2")', 'url("Vazirmatn.woff2")')
# Inject AndroidBridge adapter right before </script>
idx = html.rfind("</script>")
assert idx != -1, "Missing </script> in web_ui.HTML_PAGE"
html = html[:idx] + BRIDGE_JS + "\n" + html[idx:]

with open(os.path.join(ASSETS, "index.html"), "w", encoding="utf-8") as f:
  f.write(html)

shutil.copy2(os.path.join(ROOT, "fonts", "Vazirmatn.woff2"), os.path.join(ASSETS, "Vazirmatn.woff2"))
print(f"Synced index.html ({len(html)} bytes) + Vazirmatn.woff2 into {ASSETS}")
