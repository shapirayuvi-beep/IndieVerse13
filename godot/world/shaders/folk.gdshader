shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled;
// people and animals: the skeleton has already moved the skin when we get it. Red and green of the corners say where the two dyes go
#include "res://world/shaders/bend.gdshaderinc"
uniform sampler2D col_tex : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 dye_a : source_color = vec3(0.5);
uniform vec3 dye_b : source_color = vec3(0.5);
uniform float lift = 1.12;
varying vec3 world;
varying vec4 mask;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	mask = COLOR;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (mat3(MODEL_MATRIX) * NORMAL));
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	vec4 c = texture(col_tex, UV);
	float lum = dot(c.rgb, vec3(0.3, 0.5, 0.2)) / 0.21;
	float top = max(c.r, max(c.g, c.b));
	float grey = 1.0 - smoothstep(0.3, 0.6, (top - min(c.r, min(c.g, c.b))) / max(top, 0.01));
	c.rgb = mix(mix(c.rgb, dye_a * lum, mask.r * grey), dye_b * lum, mask.g * grey);
	float rim = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 3.0);
	ALBEDO = c.rgb * lift;
	ROUGHNESS = 0.95;
	EMISSION = c.rgb * rim * 0.35 * (1.0 - night * 0.6);
	if (mask.a < 0.6) EMISSION += c.rgb * 0.5;
}
