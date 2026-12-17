"""Compare every shared pose and timing definition with the leader's source."""
# ################## BEGIN AI-GENERATED CODE ##################
from pathlib import Path

import re
project = Path(__file__).resolve().parents[2]

leader = (project / "sesame_leader/sesame.c").read_text()

follower = (project / "sesame_follower/sesame.c").read_text()
def declaration(source, name):
    match = re.search(r"static const [^;=]+\b" + re.escape(name) + r"\s*\[[^;=]*=", source)
    assert match, f"Missing definition: {name}"
    end = source.index(";", match.end())
    text = re.sub(r"//[^\n]*|/\*.*?\*/", "", source[match.end():end], flags=re.S)
    return re.sub(r"\s+", "", text)

arrays = (
    "stand_angles", "prepare_angles", "gait_frames", "dance_start_angles", "dance_frames",
    "slap_start_angles", "slap_frames", "scissor_entry", "scissor_frames", "drag_entry",
    "drag_frames", "snow_entry", "snow_frames", "crab_rave_frames", "custom_sequences",
)

for name in arrays:
    assert declaration(leader, name) == declaration(follower, name), f"Pose mismatch: {name}"

for name in (
    "TICK_MS", "SLEW_US", "SERVO_START_GAP_MS", "DANCE_FRAME_MS", "DANCE_CYCLES",
    "SLAP_FRAME_MS", "SLAP_CYCLES", "SCISSOR_MS", "SCISSOR_CYCLES", "DRAG_LIFT_MS",
    "DRAG_SWING_MS", "DRAG_CYCLES", "SNOW_ANGEL_MS", "SNOW_ANGEL_CYCLES",
    "CRAB_CROUCH_DEG", "CRAB_EXTENDED_DEG", "CRAB_LEAN_MS", "CRAB_BOUNCE_MS", "CRAB_CYCLES",
):
    values = [re.search(r"^#define\s+" + name + r"\s+(\S+)", s, re.M) for s in (leader, follower)]
    assert all(values) and values[0][1] == values[1][1], f"Timing/angle mismatch: {name}"

assert (project / "sesame_leader/sesame_link.h").read_bytes() == (project / "sesame_follower/sesame_link.h").read_bytes()

assert (project / "sesame_leader/motion_expressions.h").read_bytes() == (project / "sesame_follower/motion_expressions.h").read_bytes()

assert (project / "sesame_leader/face_animations.h").read_bytes() == (project / "sesame_follower/face_animations.h").read_bytes()

for source_name in ("sesame_leader/oled_face.c", "sesame_follower/oled_face.c"):
    oled = (project / source_name).read_text()
    assert '#include "face_animations.h"' in oled
    assert '#include "anya_animations.h"' not in oled

assert "oled_face_message(" not in follower, "OLED debug overlay was reintroduced"

print("PASS: 15 shared pose definitions, 19 timing/angle constants, wireless IDs, and no OLED debug overlays")
# ################## END AI-GENERATED CODE ##################
