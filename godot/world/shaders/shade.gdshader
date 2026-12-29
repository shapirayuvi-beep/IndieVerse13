shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
// a dark shape that swims just under the water; the picture is drawn from its own corners, head at UV.y = 0
#include "res://world/shaders/bend.gdshaderinc"
uniform float strength = 0.42;
instance uniform float hurry = 1.0;
varying vec2 at;
void vertex() {
	vec3 v = VERTEX;
	at = UV;
	v.x += sin(TIME * 5.0 * hurry + UV.y * 4.0 + MODEL_MATRIX[3].x) * 0.10 * UV.y * UV.y;
	vec3 w = (MODEL_MATRIX * vec4(v, 1.0)).xyz;
	VERTEX = (VIEW_MATRIX * vec4(bent(w), 1.0)).xyz;
}
void fragment() {
	float x = abs(at.x - 0.5) * 2.0, y = at.y;
	float body = smoothstep(0.10, -0.06, x - 0.62 * pow(sin(clamp(y / 0.76, 0.0, 1.0) * 3.14159), 0.75));
	float tail = smoothstep(0.08, -0.04, x - 0.55 * smoothstep(0.68, 1.0, y)) * step(0.68, y) * smoothstep(1.0, 0.94, y + (0.5 - x) * 0.08);
	ALBEDO = vec3(0.03, 0.13, 0.20) * (1.0 - night * 0.6);
	ALPHA = max(body, tail) * strength;
}
