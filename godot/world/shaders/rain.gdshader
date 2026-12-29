shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
// long thin drops that fall for ever inside a box round the place we look at
#include "res://world/shaders/bend.gdshaderinc"
varying float own;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	own = hash21(at.xz * 7.0 + at.y);
	float t = TIME * (8.5 + own * 2.5) + own * 9.0;
	float high = 9.0 - mod(t, 9.0);
	vec3 lean = vec3(breeze.x, 0.0, breeze.y) * 0.10 * breeze.z;
	float base = NODE_POSITION_WORLD.y;
	at.y = base + high;
	at += lean * high;
	vec3 a = (VIEW_MATRIX * vec4(bent(at), 1.0)).xyz, b = (VIEW_MATRIX * vec4(bent(at + vec3(0.0, 0.42, 0.0) + lean * 0.42), 1.0)).xyz;
	vec3 v = mix(a, b, VERTEX.y + 0.5);
	v.x += VERTEX.x * 0.016;
	VERTEX = own < wet.x ? v : vec3(0.0, 0.0, 9.0);
}
void fragment() {
	ALBEDO = mix(vec3(0.88, 0.94, 1.0), haze.rgb, 0.35) * (1.0 - night * 0.35);
	ALPHA = 0.34 * smoothstep(0.0, 0.5, UV.y) * smoothstep(0.5, 0.2, abs(UV.x - 0.5));
}
