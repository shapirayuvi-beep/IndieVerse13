shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled, cull_disabled, shadows_disabled;
// flowers: the corner's colour is the paint, white takes the colour of the plant's own kind
#include "res://world/shaders/bend.gdshaderinc"
varying vec3 world;
varying vec3 tone;
void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world += gust(foot, 0.18 * UV.y, TIME);
	vec3 paint = COLOR.r > 0.95 && COLOR.b > 0.95 ? INSTANCE_CUSTOM.rgb : COLOR.rgb;
	tone = paint * mix(0.75, 1.1, UV.x);
	NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0));
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0));
	float air = far_air(world);
	ALBEDO = tone * (1.0 - air);
	ROUGHNESS = 1.0;
	EMISSION = haze.rgb * air;
}
