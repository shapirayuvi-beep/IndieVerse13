shader_type canvas_item;
// the sky of our taste: two slow veils of light over a deep night, and dust in three depths
uniform float wide = 1.78;
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y);
}
float veil(vec2 p) { return n(p) * 0.5 + n(p * 2.1 + 7.0) * 0.27 + n(p * 4.3 + 3.0) * 0.15 + n(p * 9.0) * 0.08; }
void fragment() {
	vec2 p = vec2(UV.x * wide, UV.y);
	float t = TIME * 0.006;
	float a = veil(p * 2.2 + vec2(t, 0.0) + 1.3 * veil(p * 1.6));
	float b = veil(p * 1.7 + vec2(4.0 - t, 9.0) + 1.1 * veil(p * 2.3 + 5.0));
	float band = exp(-pow((p.y - 0.62 + 0.28 * (p.x - 0.9)) * 2.6, 2.0));
	vec3 c = mix(vec3(0.020, 0.016, 0.075), vec3(0.055, 0.030, 0.135), UV.y);
	c += vec3(0.42, 0.10, 0.44) * smoothstep(0.42, 0.95, a) * (0.25 + band) * 0.62;
	c += vec3(0.05, 0.36, 0.50) * smoothstep(0.45, 0.95, b) * (0.30 + band) * 0.50;
	for (int k = 0; k < 3; k++) {
		float s = 34.0 + 30.0 * float(k);
		vec2 g = p * s + float(k) * 17.0, i = floor(g), f = fract(g) - 0.5;
		float r = h(i);
		vec2 o = (vec2(h(i + 3.1), h(i + 8.7)) - 0.5) * 0.7;
		float lit = smoothstep(0.80, 1.0, r) * (0.75 + 0.25 * sin(TIME * (0.3 + r) + r * 60.0));
		c += mix(vec3(0.6, 0.8, 1.0), vec3(1.0, 0.8, 0.9), h(i + 1.7)) * lit * smoothstep(0.11, 0.0, length(f - o)) * (0.85 - 0.2 * float(k));
	}
	COLOR = vec4(c, 1.0);
}
