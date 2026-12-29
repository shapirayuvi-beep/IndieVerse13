shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled, cull_disabled, shadows_disabled;
#include "res://world/shaders/bend.gdshaderinc"
varying vec3 world;
varying vec3 tone;
void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float up = UV.y;
	world += gust(foot, 0.16 * up * up, TIME);
	vec2 away = world.xz - walker.xz;                       // blades bow before our feet
	float near = smoothstep(walker.w, 0.1, length(away)) * step(abs(foot.y - walker.y), 0.6);
	world.xz += normalize(away + 0.001) * near * 0.22 * up;
	world.y -= near * 0.11 * up;
	vec3 base = meadow(foot.xz, smoothstep(0.6, 1.8, foot.y));
	tone = mix(base * 0.70, base * 1.42 + vec3(0.03, 0.035, 0.0), up) * mix(0.9, 1.12, hash21(foot.xz * 7.0));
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
