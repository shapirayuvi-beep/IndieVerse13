shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx;
#include "res://neon/shaders/city.gdshaderinc"
// people of the neon street. Red and green of the corners: where the two dyes go. Alpha below .6: this part shines by itself
uniform sampler2D col_tex : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 dye_a : source_color = vec3(0.5);
uniform vec3 dye_b : source_color = vec3(0.5);
uniform float shine = 1.7;
varying vec3 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 c = texture(col_tex, UV);
	float lum = dot(c.rgb, vec3(0.3, 0.5, 0.2)) / 0.21, top = max(c.r, max(c.g, c.b));
	float grey = 1.0 - smoothstep(0.3, 0.6, (top - min(c.r, min(c.g, c.b))) / max(top, 0.01));
	c.rgb = mix(mix(c.rgb, dye_a * lum, COLOR.r * grey), dye_b * lum, COLOR.g * grey);
	float rim = pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 2.6);
	ALBEDO = c.rgb;
	ROUGHNESS = clamp(c.a, 0.12, 1.0);
	SPECULAR = 0.45;
	vec3 gloss, light = lamps(world, normalize(mat3(INV_VIEW_MATRIX) * NORMAL), normalize(CAMERA_POSITION_WORLD - world), ROUGHNESS, gloss);
	EMISSION = (c.rgb + 0.04) * rim * vec3(0.35, 0.5, 0.75) * 0.8 + c.rgb * light + gloss * 0.5;
	if (COLOR.a < 0.6) { ALBEDO = vec3(0.0); EMISSION = c.rgb * shine; }
}
