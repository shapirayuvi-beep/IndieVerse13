shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled;
// small things that carry their colours in their corners. UV.x: how much it shines, UV.y: how much it glows by itself
#include "res://world/shaders/bend.gdshaderinc"
uniform float lift = 1.15;
uniform float wet_bed = 0.0;        // 1: flat on the ground, a little nearer to the eye so that it does not flicker
varying vec3 world;
varying vec3 paint;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	paint = COLOR.rgb;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (mat3(MODEL_MATRIX) * NORMAL));
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
	VERTEX *= 1.0 - 0.0015 * wet_bed;
}
void fragment() {
	vec3 n = normalize(NORMAL), v = normalize(VIEW);
	vec3 sky = normalize((VIEW_MATRIX * vec4(0.25, 0.9, 0.35, 0.0)).xyz);
	float spark = pow(max(0.0, dot(n, normalize(sky + v))), 38.0) * UV.x;
	float rim = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 3.0);
	float air = far_air(world);
	ALBEDO = paint * lift * (1.0 - air) * (1.0 - UV.y * 0.6);
	ROUGHNESS = 0.9;
	EMISSION = haze.rgb * air + (vec3(1.0, 0.97, 0.9) * spark * 0.55 + paint * rim * (0.22 + 0.3 * UV.x)) * (1.0 - night * 0.6) + paint * UV.y * 1.5;
}
