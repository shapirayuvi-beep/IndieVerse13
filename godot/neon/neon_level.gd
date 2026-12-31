class_name NeonLevel
extends RefCounted
## Two levels of beauty: low for a laptop without a graphics card of its own, high for all others. What each one costs stands in docs/plans/N1-speed.md

static var high: bool = false


static func apply(mirror: NeonMirror, rain: MultiMeshInstance3D) -> void:
	mirror.part = 0.5 if high else 0.36
	mirror.every = 1 if high else 2
	rain.multimesh.visible_instance_count = -1 if high else 1100
	mirror.get_viewport().msaa_3d = Viewport.MSAA_4X if high else Viewport.MSAA_2X
