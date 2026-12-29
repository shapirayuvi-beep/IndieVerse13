shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled;
// things painted in Blender: colour with shade in it, and the directions of the fine shape in the model's own space
#include "res://world/shaders/bend.gdshaderinc"
#include "res://world/shaders/seen.gdshaderinc"
uniform sampler2D col_tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D nrm_tex : filter_linear_mipmap;
uniform vec3 tint = vec3(1.0);
uniform float lift = 1.0;
uniform bool may_hide = false;
varying vec3 world;
varying mat3 turn;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	turn = mat3(normalize(MODEL_MATRIX[0].xyz), normalize(MODEL_MATRIX[1].xyz), normalize(MODEL_MATRIX[2].xyz));
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (turn * NORMAL));
}
void fragment() {
	if (may_hide && !IN_SHADOW_PASS && in_the_way(VERTEX, VIEW_MATRIX, FRAGCOORD.xy)) discard;
	vec4 c = texture(col_tex, UV);
	vec4 n = texture(nrm_tex, UV);
	NORMAL = normalize(mat3(VIEW_MATRIX) * (turn * (n.xyz * 2.0 - 1.0)));
	float air = far_air(world);
	ALBEDO = c.rgb * tint * lift * (1.0 - air);
	ROUGHNESS = mix(0.55, 1.0, c.a);
	EMISSION = haze.rgb * air;
}
