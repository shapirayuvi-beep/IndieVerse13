shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
global uniform float city_neon;
// a sign made of points of light that hangs in the air.
uniform sampler2D art : filter_nearest, source_color;
uniform vec2 dots = vec2(16.0);
uniform float strength = 1.0;
uniform float own = 0.0;
uniform float both = 1.0;          // 0: seen from the front only
void fragment() {
	vec2 uv = UV;
	if (!FRONT_FACING) uv.x = 1.0 - uv.x;
	vec4 c = texture(art, (floor(uv * dots) + 0.5) / dots);
	vec2 f = fract(uv * dots) - 0.5;
	float w = fwidth(uv.y) * dots.y;
	float dot_ = mix(smoothstep(0.52, 0.3, length(f)), 0.62, smoothstep(0.25, 0.6, w));
	float veil = 0.03 * (0.6 + 0.4 * sin(uv.y * dots.y * 6.283 - TIME * 3.0));
	float sweep = 1.0 + 0.35 * smoothstep(0.06, 0.0, abs(fract(TIME * 0.13 + own) * 1.4 - 0.2 - uv.y));
	vec2 e = min(uv, 1.0 - uv);
	float edge = smoothstep(0.0, 0.02, min(e.x, e.y));
	float turn = fract(own * 1.7) * 0.7, on = mix(0.62, 1.0, smoothstep(turn, turn + 0.3, (city_neon - 0.55) / 0.45));      // in the evening one sign after the other wakes
	ALBEDO = on * (c.rgb * c.a * (dot_ + 0.14) * 1.9 * sweep + vec3(0.25, 0.75, 1.0) * veil * edge) * strength * (FRONT_FACING ? 1.0 : both * 0.7);
}
