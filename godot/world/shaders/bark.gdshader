shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled;
#include "res://world/shaders/bend.gdshaderinc"
#include "res://world/shaders/seen.gdshaderinc"
uniform vec3 dark : source_color = vec3(0.30, 0.20, 0.14);
uniform vec3 pale : source_color = vec3(0.60, 0.45, 0.31);
varying vec3 world;
varying vec3 up_n;
varying float sky;
void vertex() {
	sky = COLOR.r;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up_n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	NORMAL = normalize(mat3(VIEW_MATRIX) * up_n);
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	if (!IN_SHADOW_PASS && in_the_way(VERTEX, VIEW_MATRIX, FRAGCOORD.xy)) discard;
	float a = vnoise(vec2(UV.x * 11.0, UV.y * 2.4)) * 0.65 + vnoise(vec2(UV.x * 24.0, UV.y * 6.0)) * 0.35;
	vec3 col = mix(dark, pale, smoothstep(0.25, 0.75, a));
	float moss = smoothstep(0.35, 0.75, up_n.y + vnoise(world.xz * 5.0) * 0.5 - 0.2) * smoothstep(1.0, 0.2, sky);
	col = mix(col, vec3(0.20, 0.31, 0.07), moss * 0.7);
	float air = far_air(world);
	ALBEDO = col * sky * (1.0 - air);
	ROUGHNESS = 1.0;
	EMISSION = haze.rgb * air;
}
