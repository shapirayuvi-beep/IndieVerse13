# 1. The Mobile renderer

Status: proposed in G0, waits for the owner's yes.

Godot 4.8 has three renderers. Measured with the same corner of Hearth (`docs/G0-report.md`), Mobile was about 4 ms faster than Forward+ with the same picture, and unlike Compatibility it did not stutter and kept the soft light. We use Mobile. The shaders stay free of anything that only Forward+ has.
