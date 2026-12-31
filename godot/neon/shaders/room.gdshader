shader_type spatial;
#include "res://neon/shaders/air.gdshaderinc"
// a window with a whole room behind it, worked out from the way we look. u, v: 0 to 1 across the glass, alpha: which room
varying vec3 world;
varying vec3 out_n;
float h1(float p) { return fract(sin(p * 127.1) * 43758.5453); }
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	out_n = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	float seed = COLOR.a * 91.0 + 1.0;
	vec3 n = out_n, right = normalize(cross(vec3(0.0, 1.0, 0.0), n));
	vec3 dir = normalize(world - CAMERA_POSITION_WORLD);
	vec3 d = vec3(dot(dir, right) / 1.7, dir.y / 1.5, max(0.02, -dot(dir, n)) / 2.0);
	vec3 p = vec3(UV, 0.0);
	vec3 far = (step(vec3(0.0), d) - p) / (d + vec3(1e-5) * (step(vec3(0.0), d) * 2.0 - 1.0));
	float t = min(far.x, min(far.y, far.z));
	vec3 q = p + d * t;
	float a = h1(seed), b = h1(seed + 3.1), c = h1(seed + 7.7);
	float lit = smoothstep(0.12, 0.3, a);
	vec3 wall = mix(vec3(0.55, 0.42, 0.36), mix(vec3(0.36, 0.34, 0.55), vec3(0.34, 0.5, 0.48), b), c);
	vec3 col;
	if (t == far.z) {                                    // the back: a shelf, a picture, somebody's plant
		col = wall;
		float shelf = step(0.62, q.y) * step(q.y, 0.65) * step(0.12, q.x) * step(q.x, 0.62);
		float books = step(0.65, q.y) * step(q.y, 0.68 + 0.13 * h1(floor(q.x * 26.0) + seed)) * step(0.14, q.x) * step(q.x, 0.6);
		col = mix(col, mix(vec3(0.7, 0.3, 0.3), vec3(0.25, 0.5, 0.7), h1(floor(q.x * 26.0) * 1.7 + seed)), books);
		col = mix(col, vec3(0.2, 0.12, 0.08), shelf);
		vec2 pic = abs(q.xy - vec2(0.78, 0.6)) - vec2(0.1, 0.13);
		col = mix(col, mix(COLOR.rgb, vec3(0.2, 0.8, 0.9), h1(floor(q.x * 24.0) + floor(q.y * 20.0) * 7.0 + seed)), step(max(pic.x, pic.y), 0.0));
		col = mix(col, vec3(0.16, 0.13, 0.2), step(q.y, 0.3) * step(0.15 + 0.3 * b, q.x) * step(q.x, 0.55 + 0.35 * b));
	} else if (t == far.x) col = wall * (0.8 - 0.3 * q.z);
	else col = d.y > 0.0 ? wall * 1.1 + vec3(3.0, 2.5, 1.9) * smoothstep(0.24, 0.12, length(q.xz - vec2(0.5, 0.45))) : wall * 0.45;
	float lamp = 1.0 / (0.5 + 3.5 * dot(q - vec3(0.5, 0.86, 0.45), q - vec3(0.5, 0.86, 0.45)));
	col *= COLOR.rgb * lamp * 1.7;
	float slat = smoothstep(0.25, 0.4, abs(fract(UV.y * 13.0) - 0.5)) * step(0.55, b) * step(0.35 + 0.5 * c, UV.y);     // a blind half way down
	col = mix(col, COLOR.rgb * 0.3, slat * 0.8);
	float drape = step(0.7, c) * (1.0 - smoothstep(0.2, 0.26, min(UV.x, 1.0 - UV.x)));
	col = mix(col, COLOR.rgb * (0.22 + 0.16 * sin(UV.x * 90.0)), drape);
	vec2 s = UV - vec2(0.36 + 0.28 * a, 0.17);                                          // somebody with ears sits on the sill and looks out
	float cat = min(length(s * vec2(1.0, 0.72)) - 0.085, length(s - vec2(0.03, 0.15)) - 0.058);
	vec2 ear = abs(s - vec2(0.03, 0.2)) - vec2(0.03, 0.0);
	cat = min(cat, max(abs(ear.x) * 1.8 + (s.y - 0.2) - 0.035, 0.18 - s.y));
	cat = min(cat, max(abs(length(s - vec2(-0.1, -0.02)) - 0.07) - 0.014, -s.y - 0.02));
	float sill = smoothstep(0.008, 0.0, cat);
	col = mix(col, vec3(0.03, 0.025, 0.05), sill * step(b, 0.45));
	ALBEDO = vec3(0.012, 0.014, 0.025);
	EMISSION = col * mix(0.05, 1.15, lit) * city_windows + col * 0.35 * city_fall.rgb + city_top.rgb * city_top.w * 0.10;
	ROUGHNESS = 0.08;
	SPECULAR = 0.7;
}
