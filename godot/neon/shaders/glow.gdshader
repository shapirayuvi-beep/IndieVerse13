shader_type spatial;
render_mode unshaded, shadows_disabled;
// what shines by itself. u: how strong, v: when it breathes. Slow and small, nothing here flashes
global uniform float city_neon;
varying float far;
void vertex() { far = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); }
void fragment() {
	float k = UV.x * (0.3 + 0.7 * city_neon) * (0.93 + 0.07 * sin(TIME * 0.8 + UV.y * 6.283));
	vec3 n = normalize(NORMAL);
	float core = clamp(dot(n, VIEW), 0.0, 1.0);
	ALBEDO = mix(COLOR.rgb, vec3(dot(COLOR.rgb, vec3(0.33)) + 0.25), 0.16 * core) * k * (0.75 + 0.45 * core);
}
