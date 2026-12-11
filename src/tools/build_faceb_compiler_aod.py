"""Build with AIR-pixel/miband11-watchface-maker (07d1f64). Pass its checkout as argv[1]."""
from pathlib import Path
import sys
from faceb_native_aod import records as native_records

from build_faceb_aod import lua_files
import faceb_languages as languages

checkout = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(checkout / "watchface-tool"))
from watchface_tool import build, facebin

out = languages.output_dir("auto")
files = lua_files((out / languages.filename("auto")).read_bytes())
entries = sorted(files.items())
script_index, = [i for i, (name, _) in enumerate(entries) if name.endswith(".lua")]
records = native_records(facebin, files)
preview = build.preview_bgra(languages.preview_path("auto"))
data = facebin.pack_face(entries, preview, "Band11 Face B", "836419324",
                         records, has_aod=True, sentinel_idx=script_index)
decoded = facebin.unpack_face(data)
assert decoded["has_aod"] and decoded["recs"] == records
assert decoded["files"] == entries and decoded["face_id"] == "836419324"
assert lua_files(data) == files and len(data) <= 3500000
(out / "band11-face-b-matched-layout-aod.face").write_bytes(data)
