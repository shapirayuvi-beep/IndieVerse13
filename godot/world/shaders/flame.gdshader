shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
#include "res://world/shaders/bend.gdshaderinc"
varying float own;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	own = fract(at.x * 3.7 + at.z * 5.3) * 20.0;
	vec3 side = normalize(vec3(VIEW_MATRIX[0].x, 0.0, VIEW_MATRIX[2].x));
	vec3 w = at + side * VERTEX.x + vec3(0.0, VERTEX.y, 0.0);
	VERTEX = (VIEW_MATRIX * vec4(bent(w), 1.0)).xyz;
}
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float n = vnoise(vec2(p.x * 2.4 + 5.0 + own, p.y * 2.6 - TIME * 2.3)) - 0.5, m = vnoise(vec2(p.x * 5.0 + own, p.y * 5.0 - TIME * 3.7)) - 0.5;
	p.x += (n * 0.55 + m * 0.2) * p.y;
	float body = (1.0 - p.y) * 0.62 * sqrt(clamp(p.y * 5.0 + 0.12, 0.0, 1.0)) - abs(p.x) + n * 0.10;
	float a = smoothstep(0.0, 0.05, body);
	vec3 c = mix(vec3(0.90, 0.16, 0.02), vec3(1.0, 0.45, 0.06), smoothstep(0.04, 0.20, body));
	c = mix(c, vec3(1.0, 0.82, 0.36), smoothstep(0.22, 0.50, body - p.y * 0.12));
	ALBEDO = c;
	ALPHA = a * 0.95;
}
