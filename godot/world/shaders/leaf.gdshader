shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled, cull_disabled;
// crowns and bushes. Colour of a corner: red = how much sky it sees, green = its own beat in the wind, blue = 1 for a card of leaves, 0 for the dark heart
#include "res://world/shaders/bend.gdshaderinc"
#include "res://world/shaders/seen.gdshaderinc"
uniform sampler2D sheet : source_color, filter_linear_mipmap;
uniform vec3 shade : source_color = vec3(0.22, 0.40, 0.16);
uniform vec3 light : source_color = vec3(0.62, 0.76, 0.28);
uniform float painted = 0.0;        // 1: the sheet's own colours (ferns, reeds)
uniform float sway = 0.05;
uniform bool may_hide = true;
varying vec3 world;
varying vec3 soft;
varying vec4 c;
varying float kind;
void vertex() {
	c = COLOR;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 at = MODEL_MATRIX[3].xz;
	kind = hash21(floor(at * 3.0));
	float h = max(0.0, world.y - MODEL_MATRIX[3].y);
	world += gust(vec3(at.x, 0.0, at.y), sway * h * 0.35, TIME);
	world += vec3(0.6, 0.5, 0.6) * sin(TIME * vec3(1.9, 2.3, 1.6) + c.g * 40.0 + world.zxy) * 0.022 * c.b * breeze.z;
	soft = normalize(mat3(MODEL_MATRIX) * NORMAL);
	NORMAL = normalize(mat3(VIEW_MATRIX) * soft);
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	vec3 col;
	if (UV.x < -0.5) {
		col = shade * c.r;
	} else {
		vec4 t = texture(sheet, UV);
		if (t.a < 0.42) discard;
		float l = dot(t.rgb, vec3(0.3, 0.55, 0.15));
		vec3 own = mix(shade, light, clamp(c.r * 0.72 + l * 1.5 - 0.22, 0.0, 1.0));
		own = mix(own, own * vec3(1.16, 0.98, 0.72), kind * 0.8) * (0.72 + l * 1.15);
		col = mix(own, t.rgb * 1.15, painted) * mix(0.62, 1.0, c.r);
	}
	if (may_hide && !IN_SHADOW_PASS && in_the_way(VERTEX, VIEW_MATRIX, FRAGCOORD.xy)) discard;
	NORMAL = normalize(mat3(VIEW_MATRIX) * soft);
	float air = far_air(world);
	ALBEDO = col * (1.0 - air);
	ROUGHNESS = 1.0;
	EMISSION = haze.rgb * air + (UV.x < -0.5 ? shade * 0.16 * (1.0 - night * 0.85) : vec3(0.0));
}
