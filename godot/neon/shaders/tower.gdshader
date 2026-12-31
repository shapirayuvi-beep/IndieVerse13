shader_type spatial;
render_mode unshaded, shadows_disabled;
// towers of the city far away: small lit windows, and what the city thinks runs up and down them. u, v in metres, alpha: which tower
varying vec3 world;
varying float far;
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	far = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
}
void fragment() {
	float size = far > 100.0 ? 1.5 : 0.72;
	vec2 g = UV / vec2(1.25, 1.7) / size, c = floor(g), f = fract(g), w = fwidth(g);
	float seen = 1.0 - smoothstep(0.35, 0.9, max(w.x, w.y));
	float r = h2(c + COLOR.a * 17.0), floor_on = step(0.35, h2(vec2(c.y, COLOR.a * 9.0)));
	float on = step(0.62, r) * floor_on;
	vec2 e = smoothstep(vec2(0.18) - w, vec2(0.18) + w, f) * smoothstep(vec2(0.18) - w, vec2(0.18) + w, 1.0 - f);
	vec3 warm = mix(vec3(1.0, 0.62, 0.28), mix(vec3(0.35, 0.8, 1.0), vec3(1.0, 0.4, 0.75), step(0.86, r)), step(0.78, r));
	float rib = 0.75 + 0.25 * smoothstep(0.08, 0.14, abs(fract(UV.x / 3.1) - 0.5)) - 0.3 * smoothstep(0.42, 0.5, abs(fract(UV.y / 13.6) - 0.5));
	vec3 col = COLOR.rgb * 0.5 * rib + warm * mix(0.13 * floor_on, on * e.x * e.y * 0.95, seen);
	float lane = floor(UV.x / 3.1), own = h2(vec2(lane, COLOR.a * 31.0));                          // the data
	float x = abs(fract(UV.x / 3.1) - 0.5) * 3.1, run = fract(UV.y * 0.035 * (0.6 + own) - TIME * (0.05 + 0.08 * own) * (own > 0.75 ? -1.0 : 1.0) + own * 7.0);
	col += mix(vec3(0.1, 0.9, 1.0), vec3(1.0, 0.25, 0.7), step(0.8, own)) * step(0.62, own) * smoothstep(0.14 + fwidth(UV.x), 0.1, x) * (0.1 + 1.6 * smoothstep(0.7, 1.0, run) * step(0.4, fract(UV.y * 0.9)));
	float up = smoothstep(-26.0, 22.0, world.y);
	vec3 air = mix(vec3(0.20, 0.055, 0.24), vec3(0.03, 0.045, 0.13), up);
	float k = 1.0 - exp(-max(0.0, far - 18.0) * mix(0.017, 0.0065, up));
	ALBEDO = mix(col, air, k);
	FOG = vec4(0.0);
}
