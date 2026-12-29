shader_type spatial;
render_mode skip_vertex_transform, specular_disabled, shadows_disabled;
// a drop of water in the air
#include "res://world/shaders/bend.gdshaderinc"
varying vec3 world;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (mat3(MODEL_MATRIX) * NORMAL));
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	float rim = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.0);
	ALBEDO = mix(vec3(0.55, 0.78, 0.84), vec3(0.95, 0.98, 1.0), rim);
}
