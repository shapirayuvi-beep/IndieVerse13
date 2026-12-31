shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// light that one can see in wet air: under lamps, up from a core. v: 0 where it is strongest
uniform vec4 tint : source_color = vec4(1.0);
uniform float strength = 0.2;
global uniform float city_windows;
varying float far;
void vertex() { far = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); }
void fragment() {
	float side = pow(abs(dot(normalize(NORMAL), VIEW)), 1.8);
	ALBEDO = tint.rgb * strength * smoothstep(0.4, 1.0, city_windows) * side * pow(clamp(1.0 - UV.y * 2.0, 0.0, 1.0), 1.7) * smoothstep(2.0, 6.0, far) * (0.92 + 0.08 * sin(TIME * 0.7 + UV.y * 9.0));
}
