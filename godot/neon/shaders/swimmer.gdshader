shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_add, depth_draw_never, fog_disabled;
// a fish of the canal as one sees it from the quay: small squares of light under the water, head at UV.y = 0
uniform vec3 tint = vec3(0.3, 0.9, 1.0);
uniform float strength = 0.9;
instance uniform float hurry = 1.0;
varying vec2 at;
void vertex() {
	at = UV;
	VERTEX.x += sin(TIME * 5.0 * hurry + UV.y * 4.0 + MODEL_MATRIX[3].x) * 0.10 * UV.y * UV.y;
}
void fragment() {
	vec2 n = vec2(9.0, 21.0);
	vec2 q = (floor(at * n) + 0.5) / n, e = abs(fract(at * n) - 0.5);
	float x = abs(q.x - 0.5) * 2.0, y = q.y;
	float body = smoothstep(0.10, -0.06, x - 0.62 * pow(sin(clamp(y / 0.76, 0.0, 1.0) * 3.14159), 0.75));
	float tail = smoothstep(0.08, -0.04, x - 0.55 * smoothstep(0.68, 1.0, y)) * step(0.68, y);
	float cube = smoothstep(0.5, 0.36, max(e.x, e.y));
	float wave = 0.65 + 0.35 * sin(TIME * 2.2 - y * 9.0);
	float halo = 0.22 * smoothstep(0.5, 0.0, length((at - vec2(0.5, 0.42)) * vec2(1.0, 0.95)));
	ALBEDO = (mix(tint, vec3(1.0), 0.25 * body * (1.0 - x)) * max(body, tail) * cube * wave + tint * halo) * strength;
}
