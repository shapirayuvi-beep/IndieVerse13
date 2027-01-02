shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
// somebody who has drunk light
uniform vec3 tint : source_color = vec3(0.4, 0.9, 1.0);
void fragment() {
	float rim = pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 1.6);
	ALBEDO = tint * (0.16 + 1.15 * rim) * (0.88 + 0.12 * sin(TIME * 1.3));
}
