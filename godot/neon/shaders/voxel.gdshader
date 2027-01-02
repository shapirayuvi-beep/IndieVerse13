shader_type spatial;
render_mode diffuse_lambert_wrap;
#include "res://neon/shaders/city.gdshaderinc"
// cubes: the tree of pixels stands in the wind, the fish of light swims. u: how much it glows, v: how far along the fish
uniform float swims = 0.0;
global uniform vec4 city_leaf_a;           // the leaves of this season, dark and light. w: how much of it there is
global uniform vec4 city_leaf_b;
varying vec3 col;
varying float beat;
varying vec3 lit;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (swims > 0.5) {
		VERTEX.x += sin(TIME * 2.1 - UV.y * 3.6) * 0.26 * (0.12 + UV.y * UV.y);
		beat = 0.75 + 0.25 * sin(TIME * 1.3 + UV.y * 9.0);
	} else {
		float up = smoothstep(1.8, 4.5, w.y);
		VERTEX += vec3(sin(TIME * 0.9 + w.y * 1.3 + w.z), 0.35 * sin(TIME * 1.3 + w.x * 2.0), cos(TIME * 0.7 + w.x)) * 0.045 * up;
		beat = 1.0;
	}
	col = COLOR.rgb;
	if (swims < 0.5 && UV.x > 0.2 && UV.x < 0.8) col = mix(col, mix(city_leaf_a.rgb, city_leaf_b.rgb, clamp(COLOR.g * 3.2, 0.0, 1.0)), city_leaf_a.w);
	vec3 n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	if (swims < 0.5) col = mix(col, SNOW * 1.5, snow_on(w, n.y, 0.5 + 0.5 * sin(w.x * 9.0) * sin(w.z * 7.0)) * 0.85);
	vec3 shine;
	lit = lamps(w, normalize(mat3(MODEL_MATRIX) * NORMAL), vec3(0.0, 1.0, 0.0), 1.0, shine) * (1.0 - swims);
}
void fragment() {
	ALBEDO = col * (1.0 - 0.8 * swims);
	ROUGHNESS = 0.6;
	EMISSION = col * (UV.x * beat * mix(0.75, 0.95, swims) * (0.35 + 0.65 * city_neon) + lit);
}
