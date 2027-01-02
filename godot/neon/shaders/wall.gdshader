shader_type spatial;
render_mode specular_schlick_ggx;
#include "res://neon/shaders/city.gdshaderinc"
// walls and things of the neon street: painted by corner, dirty and wet from one picture. alpha of the corner: how rough
uniform sampler2D grunge : filter_linear_mipmap, repeat_enable;
uniform float swept = 0.0;              // 1: somebody keeps it free of snow
uniform sampler2D grunge_nrm : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 dye : source_color = vec3(1.0);   // the colour a piece of furniture was given
varying vec3 world;
varying vec3 flat_n;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	flat_n = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 g = texture(grunge, UV * 0.23 + floor(COLOR.a * 40.0) * 0.137).rgb;
	float drip = texture(grunge, vec2(UV.x * 0.37, UV.y * 0.05)).b;
	float rough = COLOR.a, up = clamp(flat_n.y, 0.0, 1.0), old = smoothstep(0.3, 0.9, rough);
	vec3 c = COLOR.rgb * dye * mix(1.0, 0.55 + 0.75 * g.r, 0.35 + 0.5 * old);
	c *= mix(1.0, 0.78 + 0.3 * drip, old * (1.0 - up));
	vec2 seam = abs(fract(UV / vec2(1.45, 1.1) + vec2(0.5 * floor(mod(UV.y / 1.1, 2.0)), 0.0)) - 0.5);
	vec2 sw = fwidth(UV) / vec2(1.45, 1.1);
	float cut = max(smoothstep(0.492 - sw.x * 1.2, 0.5, seam.x), smoothstep(0.49 - sw.y * 1.2, 0.5, seam.y)) * smoothstep(0.75, 0.88, rough) * (1.0 - up);
	c *= 1.0 - 0.55 * cut;
	c = mix(c, c * vec3(0.55, 0.62, 0.72), old * smoothstep(0.9, 0.0, world.y) * g.g);
	float snow = snow_on(world, flat_n.y, texture(grunge, world.xz * 0.31).r) * (1.0 - swept);
	c = mix(c, SNOW, snow);
	old = mix(old, 1.0, snow);
	// the small bumps, laid along the letters u and v without asking for tangents
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX);
	vec2 ux = dFdx(UV), uy = dFdy(UV);
	vec3 t = dx * uy.y - dy * ux.y, b = dy * ux.x - dx * uy.x;
	float s = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-14));
	vec3 bump = texture(grunge_nrm, UV * 0.5).xyz * 2.0 - 1.0;
	NORMAL = normalize(NORMAL + (t * s * bump.x + b * s * bump.y) * (0.02 + 0.10 * old));
	ALBEDO = c * 0.9;
	float wetness = (0.35 + 0.65 * smoothstep(0.35, 0.75, drip)) * (0.3 + 0.7 * city_wet);
	ROUGHNESS = clamp(mix(rough, rough * 0.42, wetness * 0.8) - 0.12 * up, 0.1, 1.0);
	ROUGHNESS = mix(ROUGHNESS, 0.95, snow);
	SPECULAR = 0.55;
	METALLIC = 0.35 * (1.0 - old);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	vec3 shine, n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
	EMISSION = c * rim * vec3(0.16, 0.14, 0.3) + c * 0.9 * lamps(world, n, normalize(CAMERA_POSITION_WORLD - world), ROUGHNESS, shine);
	EMISSION += shine * mix(vec3(0.5), c, METALLIC);
}
