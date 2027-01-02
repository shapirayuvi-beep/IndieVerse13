shader_type spatial;
render_mode unshaded, shadows_disabled;
// a lamp one has set up: the colour it was given, and whether it is on. u: how strong, v: when it breathes
uniform vec3 dye : source_color = vec3(1.0);
uniform float on = 1.0;
void fragment() {
	float core = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), k = UV.x * (0.96 + 0.04 * sin(TIME * 0.7 + UV.y * 6.283));
	vec3 lit = mix(dye, vec3(1.0, 0.93, 0.8), 0.06 + 0.30 * core * core) * k * (0.66 + 0.42 * core);
	ALBEDO = mix(dye * (0.16 + 0.16 * core), lit, on);
}
