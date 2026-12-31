shader_type spatial;
render_mode unshaded, shadows_disabled;
// a little game that plays itself on every screen, in big pixels. alpha: which one
float h(float p) { return fract(sin(p * 91.7) * 4375.85); }
void fragment() {
	vec2 g = vec2(32.0, 24.0), c = floor(UV * g);
	float s = COLOR.a, t = floor(TIME * 7.0 + s * 300.0), x = c.x + t;
	vec3 night = mix(vec3(0.03, 0.02, 0.12), COLOR.rgb * 0.32, c.y / g.y);
	vec3 col = night + vec3(0.7) * step(0.985, h(floor(x * 0.25) * 7.3 + c.y * 3.1 + s)) * step(12.0, c.y);
	float hill = floor(6.0 + 3.0 * sin(x * 0.12 + s * 9.0) + 2.0 * sin(x * 0.31));
	col = mix(col, COLOR.rgb * 0.34, step(c.y, hill));
	float ground = 3.0 + floor(h(floor(x / 6.0) + s) * 3.0);
	col = mix(col, mix(COLOR.rgb, vec3(0.2, 0.9, 0.6), 0.5) * (0.5 + 0.3 * mod(x + c.y, 2.0)), step(c.y, ground));
	col = mix(col, vec3(1.0, 0.8, 0.25), step(abs(mod(x, 9.0) - 4.0), 0.5) * step(abs(c.y - ground - 5.0), 0.6));
	float me = 3.0 + floor(h(floor((8.0 + t) / 6.0) + s) * 3.0) + floor(abs(sin(TIME * 2.2 + s * 9.0)) * 5.0);
	vec2 m = c - vec2(8.0, me + 1.0);
	col = mix(col, vec3(1.0, 0.95, 0.9), step(0.0, m.x) * step(m.x, 2.0) * step(0.0, m.y) * step(m.y, 3.0));
	col = mix(col, vec3(1.0, 0.3, 0.5), step(0.0, m.x) * step(m.x, 2.0) * step(2.0, m.y) * step(m.y, 2.5));
	vec2 f = fract(UV * g);
	float grid = min(1.0, fwidth(UV.x) * g.x * 1.6);
	col *= mix(smoothstep(0.0, 0.16, min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y))), 0.85, grid);
	vec2 e = abs(UV - 0.5) * 2.0;
	ALBEDO = col * 1.25 * (1.0 - 0.35 * pow(max(e.x, e.y), 6.0));
}
